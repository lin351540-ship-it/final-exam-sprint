"""Zero-SDK, zero-JDK, pure Python 3.10+ Android APK builder & v1+v2 signer.

Requires ONLY Python standard library (zero pip packages, zero Android Studio, zero JDK).
Builds Android 8.0–15 installable APKs from the prebuilt `android/base-shell.apk` template:
  1. Binary AndroidManifest.xml (AXML) patcher: updates package name, app label,
     versionName, and integer android:versionCode while preserving chunk alignment.
  2. Standard ZIP packing with uncompressed 4-byte aligned `resources.arsc` (Android 11+ requirement).
  3. Persistent local RSA-2048 signing identity + self-signed X.509 v3 DER certificate
     (`~/.qimo-android/pure-signing.json`), guaranteeing consistent certificate SHA-256 across upgrades.
  4. Full APK Signature Scheme v1 (JAR MANIFEST.MF / CERT.SF / CERT.RSA PKCS#7 SignedData)
     AND APK Signature Scheme v2 (APK Signing Block, ID 0x7109871a, 1MB Merkle SHA-256 + RSASSA-PKCS1-v1_5).
"""

from __future__ import annotations

from base64 import b64decode, b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import struct
import tempfile
import time
import zlib
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ANDROID_DIR = Path(__file__).resolve().parent.parent / "android"
BASE_SHELL_APK = ANDROID_DIR / "base-shell.apk"
PLACEHOLDER_PACKAGE = "cn.qimo.reader.c000000000000000000000000"
PLACEHOLDER_LABEL = "QIMO_APP_LABEL_PLACEHOLDER_V7"
PLACEHOLDER_VERNAME = "7.0.1"
ATTR_VERSION_CODE_RES_ID = 0x0101021B

# Android APK Signature Scheme v2 constants
APK_SIG_BLOCK_MAGIC = b"APK Sig Block 42"
APK_SIG_SCHEME_V2_ID = 0x7109871A
SIG_RSA_PKCS1_V1_5_SHA256 = 0x0103
CHUNK_SIZE = 1024 * 1024

# SHA-256 DigestInfo DER prefix for RSASSA-PKCS1-v1_5
_SHA256_DER_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


class PureApkError(RuntimeError):
    """Recoverable error in the zero-SDK pure-Python APK engine."""


# ============================================================================
# 1. Pure-Python RSA-2048 + ASN.1 DER + Self-Signed X.509 v3 + PKCS#7 (v1)
# ============================================================================

_SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
    157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233,
    239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317,
    331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419,
    421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503,
)


def _is_probable_prime(n: int, rounds: int = 24) -> bool:
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while (d & 1) == 0:
        d >>= 1
        s += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _gen_prime(bits: int) -> int:
    while True:
        cand = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if _is_probable_prime(cand):
            return cand


def _generate_rsa_2048() -> dict:
    e = 65537
    while True:
        p = _gen_prime(1024)
        q = _gen_prime(1024)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        try:
            d = pow(e, -1, phi)
        except ValueError:
            continue
        n = p * q
        if n.bit_length() == 2048:
            return {"n": n, "e": e, "d": d, "p": p, "q": q}


def _rsa_sign_sha256(key: dict, data: bytes) -> bytes:
    n = key["n"]
    d = key["d"]
    k = (n.bit_length() + 7) // 8
    t = _SHA256_DER_PREFIX + sha256(data).digest()
    ps_len = k - len(t) - 3
    if ps_len < 8:
        raise PureApkError("RSA key too small for SHA-256 PKCS#1 v1.5")
    em = b"\x00\x01" + (b"\xff" * ps_len) + b"\x00" + t
    m = int.from_bytes(em, "big")
    # Fast CRT when p, q present
    if "p" in key and "q" in key:
        p, q = key["p"], key["q"]
        dp = d % (p - 1)
        dq = d % (q - 1)
        qinv = pow(q, -1, p)
        m1 = pow(m % p, dp, p)
        m2 = pow(m % q, dq, q)
        h = (qinv * (m1 - m2)) % p
        sig_int = m2 + h * q
    else:
        sig_int = pow(m, d, n)
    return sig_int.to_bytes(k, "big")


# Minimal ASN.1 DER encoders
def _der_len(length: int) -> bytes:
    if length < 0x80:
        return bytes([length])
    raw = length.to_bytes((length.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _der_tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _der_len(len(body)) + body


def _der_int(value: int) -> bytes:
    if value < 0:
        raise ValueError("negative DER int unsupported")
    if value == 0:
        raw = b"\x00"
    else:
        raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
        if raw[0] & 0x80:
            raw = b"\x00" + raw
    return _der_tlv(0x02, raw)


def _der_oid(oid_str: str) -> bytes:
    parts = [int(x) for x in oid_str.split(".")]
    out = bytearray([40 * parts[0] + parts[1]])
    for val in parts[2:]:
        if val == 0:
            out.append(0)
        else:
            buf = []
            while val:
                buf.append(val & 0x7F)
                val >>= 7
            buf.reverse()
            for i in range(len(buf) - 1):
                out.append(buf[i] | 0x80)
            out.append(buf[-1])
    return _der_tlv(0x06, bytes(out))


def _der_seq(*items: bytes) -> bytes:
    return _der_tlv(0x30, b"".join(items))


def _der_set(*items: bytes) -> bytes:
    return _der_tlv(0x31, b"".join(items))


def _der_null() -> bytes:
    return b"\x05\x00"


def _der_bit_string(data: bytes) -> bytes:
    return _der_tlv(0x03, b"\x00" + data)


def _der_octet_string(data: bytes) -> bytes:
    return _der_tlv(0x04, data)


def _der_utf8_string(text: str) -> bytes:
    return _der_tlv(0x0C, text.encode("utf-8"))


def _der_generalized_time(year: int, month: int, day: int) -> bytes:
    return _der_tlv(0x18, f"{year:04d}{month:02d}{day:02d}000000Z".encode("ascii"))


def _der_utc_time(year: int, month: int, day: int) -> bytes:
    return _der_tlv(0x17, f"{year % 100:02d}{month:02d}{day:02d}000000Z".encode("ascii"))


def _spki_der(key: dict) -> bytes:
    """SubjectPublicKeyInfo DER bytes (needed by both X.509 cert and APK v2 signing block)."""
    alg_rsa = _der_seq(_der_oid("1.2.840.113549.1.1.1"), _der_null())
    rsa_pub = _der_seq(_der_int(key["n"]), _der_int(key["e"]))
    return _der_seq(alg_rsa, _der_bit_string(rsa_pub))


def _build_self_signed_cert_der(key: dict, cn: str = "Final Exam Sprint Local Signer") -> tuple[bytes, bytes, int]:
    """Return (cert_der, issuer_dn_der, serial_number)."""
    serial = secrets.randbits(120) | 1
    alg_sha256_rsa = _der_seq(_der_oid("1.2.840.113549.1.1.11"), _der_null())
    rdn = _der_set(_der_seq(_der_oid("2.5.4.3"), _der_utf8_string(cn)))
    name_dn = _der_seq(rdn)
    # Validity: 2025-01-01 to 2055-01-01 (UTCTime for <2050, GeneralizedTime for >=2050 per RFC 5280)
    validity = _der_seq(_der_utc_time(2025, 1, 1), _der_generalized_time(2055, 1, 1))
    spki = _spki_der(key)
    version = _der_tlv(0xA0, _der_int(2))  # X.509 v3
    tbs = _der_seq(version, _der_int(serial), alg_sha256_rsa, name_dn, validity, name_dn, spki)
    sig = _rsa_sign_sha256(key, tbs)
    cert_der = _der_seq(tbs, alg_sha256_rsa, _der_bit_string(sig))
    return cert_der, name_dn, serial


def _build_pkcs7_signed_data(sf_bytes: bytes, key: dict, cert_der: bytes, issuer_dn: bytes, serial: int) -> bytes:
    """Build valid DER PKCS#7 / CMS SignedData for META-INF/CERT.RSA (APK v1)."""
    oid_signed_data = _der_oid("1.2.840.113549.1.7.2")
    oid_data = _der_oid("1.2.840.113549.1.7.1")
    alg_sha256 = _der_seq(_der_oid("2.16.840.1.101.3.4.2.1"), _der_null())
    alg_rsa = _der_seq(_der_oid("1.2.840.113549.1.1.1"), _der_null())

    sig_bytes = _rsa_sign_sha256(key, sf_bytes)
    issuer_and_serial = _der_seq(issuer_dn, _der_int(serial))
    signer_info = _der_seq(
        _der_int(1),           # version = 1
        issuer_and_serial,
        alg_sha256,            # digestAlgorithm
        alg_rsa,               # digestEncryptionAlgorithm
        _der_octet_string(sig_bytes),
    )
    encap_content_info = _der_seq(oid_data)  # detached signature
    signed_data = _der_seq(
        _der_int(1),                      # version = 1
        _der_set(alg_sha256),             # digestAlgorithms
        encap_content_info,
        _der_tlv(0xA0, cert_der),         # [0] IMPLICIT certificates
        _der_set(signer_info),            # signerInfos
    )
    return _der_seq(oid_signed_data, _der_tlv(0xA0, signed_data))


def load_or_create_pure_identity(config_dir: Path | None = None) -> dict:
    """Load or auto-generate persistent RSA-2048 signing identity in ~/.qimo-android/pure-signing.json."""
    if config_dir is None:
        env_cfg = os.environ.get("QIMO_ANDROID_SIGNING_CONFIG")
        config_dir = Path(env_cfg).expanduser().resolve().parent if env_cfg else (Path.home() / ".qimo-android")
    config_dir.mkdir(parents=True, exist_ok=True)
    path = config_dir / "pure-signing.json"
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        cert_der = b64decode(data["cert_der_b64"])
        issuer_dn = b64decode(data["issuer_dn_b64"])
        key = {k: int(data["key"][k], 16) for k in ("n", "e", "d", "p", "q")}
        return {
            "key": key,
            "cert_der": cert_der,
            "issuer_dn": issuer_dn,
            "serial": int(data["serial"]),
            "spki_der": _spki_der(key),
            "cert_sha256": sha256(cert_der).hexdigest().lower(),
        }
    key = _generate_rsa_2048()
    cert_der, issuer_dn, serial = _build_self_signed_cert_der(key)
    payload = {
        "format": "qimo-pure-rsa2048-v1",
        "key": {k: format(key[k], "x") for k in ("n", "e", "d", "p", "q")},
        "cert_der_b64": b64encode(cert_der).decode("ascii"),
        "issuer_dn_b64": b64encode(issuer_dn).decode("ascii"),
        "serial": str(serial),
        "cert_sha256": sha256(cert_der).hexdigest().lower(),
    }
    tmp = config_dir / f".pure-signing-{secrets.token_hex(6)}.tmp"
    encoded = json.dumps(payload, indent=2).encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(tmp, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    if os.name != "nt":
        tmp.chmod(0o600)
    os.replace(tmp, path)
    return {
        "key": key,
        "cert_der": cert_der,
        "issuer_dn": issuer_dn,
        "serial": serial,
        "spki_der": _spki_der(key),
        "cert_sha256": payload["cert_sha256"],
    }


# ============================================================================
# 2. Binary AndroidManifest.xml (AXML) Patcher
# ============================================================================

def _decode_utf16_pool_string(buf: bytes, off: int) -> tuple[str, int]:
    u16_len = struct.unpack_from("<H", buf, off)[0]
    pos = off + 2
    if u16_len & 0x8000:
        low = struct.unpack_from("<H", buf, pos)[0]
        u16_len = ((u16_len & 0x7FFF) << 16) | low
        pos += 2
    raw = buf[pos : pos + u16_len * 2]
    return raw.decode("utf-16le"), pos + u16_len * 2 + 2


def _encode_utf16_pool_string(text: str) -> bytes:
    raw = text.encode("utf-16le")
    u16_len = len(raw) // 2
    if u16_len >= 0x8000:
        hdr = struct.pack("<HH", 0x8000 | (u16_len >> 16), u16_len & 0xFFFF)
    else:
        hdr = struct.pack("<H", u16_len)
    return hdr + raw + b"\x00\x00"


def _decode_utf8_pool_string(buf: bytes, off: int) -> tuple[str, int]:
    pos = off
    # char count (1 or 2 bytes)
    c1 = buf[pos]
    pos += 1
    if c1 & 0x80:
        pos += 1
    # byte count (1 or 2 bytes)
    b1 = buf[pos]
    pos += 1
    if b1 & 0x80:
        b2 = buf[pos]
        pos += 1
        blen = ((b1 & 0x7F) << 8) | b2
    else:
        blen = b1
    raw = buf[pos : pos + blen]
    return raw.decode("utf-8"), pos + blen + 1


def _encode_utf8_pool_string(text: str) -> bytes:
    raw = text.encode("utf-8")
    clen = len(text)
    blen = len(raw)
    hdr = bytearray()
    if clen >= 0x80:
        hdr.extend([0x80 | (clen >> 8), clen & 0xFF])
    else:
        hdr.append(clen)
    if blen >= 0x80:
        hdr.extend([0x80 | (blen >> 8), blen & 0xFF])
    else:
        hdr.append(blen)
    return bytes(hdr) + raw + b"\x00"


def patch_axml_manifest(manifest_bytes: bytes, package: str, label: str, version_code: int, version_name: str) -> bytes:
    """Patch package, application label, versionName and integer versionCode in binary AndroidManifest.xml."""
    if len(manifest_bytes) < 8:
        raise PureApkError("AndroidManifest.xml 损坏。")
    top_type, top_hdr_size, top_size = struct.unpack_from("<HHI", manifest_bytes, 0)
    if top_type != 0x0003:
        raise PureApkError("AndroidManifest.xml 不是合法的二进制 AXML。")

    # First chunk inside RES_XML_TYPE is RES_STRING_POOL_TYPE (0x0001)
    sp_off = top_hdr_size
    sp_type, sp_hdr_size, sp_size = struct.unpack_from("<HHI", manifest_bytes, sp_off)
    if sp_type != 0x0001:
        raise PureApkError("AXML 缺少字符串池。")

    str_count, style_count, flags, strings_start, styles_start = struct.unpack_from("<IIIII", manifest_bytes, sp_off + 8)
    is_utf8 = bool(flags & (1 << 8))
    offsets_base = sp_off + sp_hdr_size
    data_base = sp_off + strings_start

    strings = []
    for i in range(str_count):
        rel_off = struct.unpack_from("<I", manifest_bytes, offsets_base + i * 4)[0]
        if is_utf8:
            s, _ = _decode_utf8_pool_string(manifest_bytes, data_base + rel_off)
        else:
            s, _ = _decode_utf16_pool_string(manifest_bytes, data_base + rel_off)
        strings.append(s)

    replacements = {
        PLACEHOLDER_PACKAGE: package,
        PLACEHOLDER_LABEL: label,
        PLACEHOLDER_VERNAME: version_name,
    }
    replaced_keys = set()
    new_strings = []
    for s in strings:
        if s in replacements:
            new_strings.append(replacements[s])
            replaced_keys.add(s)
        else:
            new_strings.append(s)
    if PLACEHOLDER_PACKAGE not in replaced_keys or PLACEHOLDER_LABEL not in replaced_keys:
        raise PureApkError("base-shell.apk 的 AndroidManifest.xml 缺少预期占位符。")

    # Rebuild string pool
    new_offsets = bytearray()
    new_str_data = bytearray()
    for s in new_strings:
        new_offsets.extend(struct.pack("<I", len(new_str_data)))
        new_str_data.extend(_encode_utf8_pool_string(s) if is_utf8 else _encode_utf16_pool_string(s))
    # 4-byte align string data
    while len(new_str_data) % 4 != 0:
        new_str_data.append(0)

    style_offsets = b""
    style_data = b""
    if style_count > 0:
        style_offsets_start = offsets_base + str_count * 4
        style_offsets = manifest_bytes[style_offsets_start : style_offsets_start + style_count * 4]
        style_data = manifest_bytes[sp_off + styles_start : sp_off + sp_size]

    new_strings_start = sp_hdr_size + len(new_offsets) + len(style_offsets)
    new_styles_start = (new_strings_start + len(new_str_data)) if style_count > 0 else 0
    new_sp_size = new_strings_start + len(new_str_data) + len(style_data)
    new_sp_hdr = struct.pack(
        "<HHIIIIII",
        sp_type, sp_hdr_size, new_sp_size,
        str_count, style_count, flags, new_strings_start, new_styles_start,
    )
    new_sp_chunk = new_sp_hdr + bytes(new_offsets) + style_offsets + bytes(new_str_data) + style_data

    rest = bytearray(manifest_bytes[sp_off + sp_size :])

    # Walk remaining chunks to patch integer android:versionCode (attr resource id 0x0101021B)
    res_ids: list[int] = []
    pos = 0
    while pos + 8 <= len(rest):
        ctype, chdr, csize = struct.unpack_from("<HHI", rest, pos)
        if csize < 8 or pos + csize > len(rest):
            break
        if ctype == 0x0180:  # RES_XML_RESOURCE_MAP_TYPE
            count = (csize - chdr) // 4
            res_ids = list(struct.unpack_from(f"<{count}I", rest, pos + chdr))
        elif ctype == 0x0102:  # RES_XML_START_ELEMENT_TYPE
            # body after header: ns(4), name(4), attrStart(2), attrSize(2), attrCount(2), idIdx(2), classIdx(2), styleIdx(2)
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", rest, pos + chdr + 8)
            attr_base = pos + chdr + attr_start
            for i in range(attr_count):
                aoff = attr_base + i * attr_size
                _ans, aname_idx, _araw, _vsize, _vres, vtype, _vdata = struct.unpack_from("<IIIHBBI", rest, aoff)
                if 0 <= aname_idx < len(res_ids) and res_ids[aname_idx] == ATTR_VERSION_CODE_RES_ID and vtype == 0x10:
                    struct.pack_into("<I", rest, aoff + 16, int(version_code))
        pos += csize

    new_total_size = top_hdr_size + len(new_sp_chunk) + len(rest)
    return struct.pack("<HHI", top_type, top_hdr_size, new_total_size) + new_sp_chunk + bytes(rest)


# ============================================================================
# 3. APK v1 (JAR) Manifest & Signature File Generation + 4-byte Aligned ZIP
# ============================================================================

def _wrap_mf_line(key: str, value: str) -> bytes:
    """Wrap JAR manifest header lines at <= 72 UTF-8 bytes per JAR specification."""
    raw = f"{key}: {value}".encode("utf-8")
    if len(raw) <= 70:
        return raw + b"\r\n"
    out = bytearray(raw[:70])
    out.extend(b"\r\n")
    idx = 70
    while idx < len(raw):
        chunk = raw[idx : idx + 69]
        out.extend(b" " + chunk + b"\r\n")
        idx += 69
    return bytes(out)


def _build_v1_files(entries: list[tuple[str, bytes, int]], identity: dict) -> list[tuple[str, bytes, int]]:
    """Build META-INF/MANIFEST.MF, META-INF/CERT.SF, META-INF/CERT.RSA."""
    mf = bytearray()
    mf.extend(b"Manifest-Version: 1.0\r\nCreated-By: Final-Exam-Sprint PureApk 7.0\r\n\r\n")

    sf_sections = bytearray()
    for name, data, _compress in entries:
        digest_b64 = b64encode(sha256(data).digest()).decode("ascii")
        sec = bytearray()
        sec.extend(_wrap_mf_line("Name", name))
        sec.extend(_wrap_mf_line("SHA-256-Digest", digest_b64))
        sec.extend(b"\r\n")
        mf.extend(sec)

        sec_digest_b64 = b64encode(sha256(bytes(sec)).digest()).decode("ascii")
        sf_sections.extend(_wrap_mf_line("Name", name))
        sf_sections.extend(_wrap_mf_line("SHA-256-Digest", sec_digest_b64))
        sf_sections.extend(b"\r\n")

    mf_bytes = bytes(mf)
    sf = bytearray()
    sf.extend(b"Signature-Version: 1.0\r\nCreated-By: Final-Exam-Sprint PureApk 7.0\r\n")
    sf.extend(_wrap_mf_line("SHA-256-Digest-Manifest", b64encode(sha256(mf_bytes).digest()).decode("ascii")))
    # Mandatory Android v2 header inside v1 .SF to prevent downgrade stripping
    sf.extend(b"X-Android-APK-Signed: 2\r\n\r\n")
    sf.extend(sf_sections)
    sf_bytes = bytes(sf)

    rsa_bytes = _build_pkcs7_signed_data(
        sf_bytes, identity["key"], identity["cert_der"], identity["issuer_dn"], identity["serial"]
    )
    return [
        ("META-INF/MANIFEST.MF", mf_bytes, ZIP_DEFLATED),
        ("META-INF/CERT.SF", sf_bytes, ZIP_DEFLATED),
        ("META-INF/CERT.RSA", rsa_bytes, ZIP_DEFLATED),
    ]


def _write_aligned_zip(entries: list[tuple[str, bytes, int]]) -> bytes:
    """Write a standard ZIP with 4-byte aligned ZIP_STORED entries (exact zipalign behavior)."""
    local_parts = bytearray()
    central_parts = bytearray()
    for name, data, comp_type in entries:
        name_bytes = name.encode("utf-8")
        crc = zlib.crc32(data) & 0xFFFFFFFF
        if comp_type == ZIP_DEFLATED:
            comp_obj = zlib.compressobj(6, zlib.DEFLATED, -15)
            payload = comp_obj.compress(data) + comp_obj.flush()
            method = 8
        else:
            payload = data
            method = 0

        local_offset = len(local_parts)
        extra = b""
        if comp_type == ZIP_STORED:
            # Align data start offset to 4-byte boundary (Android 11+ resources.arsc requirement)
            data_start = local_offset + 30 + len(name_bytes)
            rem = data_start % 4
            if rem != 0:
                extra = b"\x00" * (4 - rem)

        # DOS date/time fixed deterministic 2026-01-01 00:00:00
        dos_time, dos_date = 0, ((2026 - 1980) << 9) | (1 << 5) | 1
        flags = 0x0800  # UTF-8 filename flag

        local_hdr = struct.pack(
            "<IHHHHHIIIHH",
            0x04034B50, 20, flags, method, dos_time, dos_date,
            crc, len(payload), len(data), len(name_bytes), len(extra),
        )
        local_parts.extend(local_hdr)
        local_parts.extend(name_bytes)
        local_parts.extend(extra)
        local_parts.extend(payload)

        cd_hdr = struct.pack(
            "<IHHHHHHIIIHHHHHII",
            0x02014B50, 20, 20, flags, method, dos_time, dos_date,
            crc, len(payload), len(data), len(name_bytes), 0, 0, 0, 0, 0, local_offset,
        )
        central_parts.extend(cd_hdr)
        central_parts.extend(name_bytes)

    cd_offset = len(local_parts)
    cd_size = len(central_parts)
    n = len(entries)
    eocd = struct.pack(
        "<IHHHHIIH",
        0x06054B50, 0, 0, n, n, cd_size, cd_offset, 0,
    )
    return bytes(local_parts) + bytes(central_parts) + eocd


# ============================================================================
# 4. APK Signature Scheme v2 (APK Signing Block, ID 0x7109871a)
# ============================================================================

def _u32_lp(data: bytes) -> bytes:
    """uint32 little-endian length-prefixed byte sequence."""
    return struct.pack("<I", len(data)) + data


def _compute_apk_v2_content_digest_sha256(sec1: bytes, sec3: bytes, eocd_for_hash: bytes) -> bytes:
    """Compute APK Signature Scheme v2 1MB-chunk Merkle root SHA-256 digest over sections 1, 3, 4."""
    chunk_digests = []
    for section in (sec1, sec3, eocd_for_hash):
        pos = 0
        total = len(section)
        while pos < total:
            chunk = section[pos : pos + CHUNK_SIZE]
            h = sha256()
            h.update(b"\xa5")
            h.update(struct.pack("<I", len(chunk)))
            h.update(chunk)
            chunk_digests.append(h.digest())
            pos += CHUNK_SIZE
    top = sha256()
    top.update(b"\x5a")
    top.update(struct.pack("<I", len(chunk_digests)))
    for d in chunk_digests:
        top.update(d)
    return top.digest()


def _apply_apk_v2_signature(zip_bytes: bytes, identity: dict) -> bytes:
    """Insert APK Signing Block with valid v2 signature before Central Directory and update EOCD."""
    eocd_off = zip_bytes.rfind(b"\x50\x4b\x05\x06")
    if eocd_off < 0 or len(zip_bytes) - eocd_off < 22:
        raise PureApkError("ZIP EOCD 未找到。")
    cd_size, cd_offset = struct.unpack_from("<II", zip_bytes, eocd_off + 12)
    sec1 = zip_bytes[:cd_offset]
    sec3 = zip_bytes[cd_offset:eocd_off]
    eocd = bytearray(zip_bytes[eocd_off:])

    # Per APK Signature Scheme v2 spec: during digest calculation, EOCD CD offset is set to sec1 length (cd_offset)
    # which it already is before inserting the signing block!
    content_digest = _compute_apk_v2_content_digest_sha256(sec1, sec3, bytes(eocd))

    # Build signed_data:
    #   digests: length-prefixed sequence of length-prefixed (sig_alg_id, length-prefixed digest)
    #   certificates: length-prefixed sequence of length-prefixed X.509 DER cert
    #   additional_attributes: length-prefixed empty
    digest_entry = _u32_lp(struct.pack("<I", SIG_RSA_PKCS1_V1_5_SHA256) + _u32_lp(content_digest))
    digests_block = _u32_lp(digest_entry)
    certs_block = _u32_lp(_u32_lp(identity["cert_der"]))
    attrs_block = _u32_lp(b"")
    signed_data = digests_block + certs_block + attrs_block

    sig_raw = _rsa_sign_sha256(identity["key"], signed_data)
    sig_entry = _u32_lp(struct.pack("<I", SIG_RSA_PKCS1_V1_5_SHA256) + _u32_lp(sig_raw))
    signatures_block = _u32_lp(sig_entry)
    pub_key_block = _u32_lp(identity["spki_der"])

    signer = _u32_lp(_u32_lp(signed_data) + signatures_block + pub_key_block)
    v2_value = _u32_lp(signer)

    # ID-value pair: uint64 pair_len (= 4 + len(value)), uint32 id, value
    pair = struct.pack("<QI", 4 + len(v2_value), APK_SIG_SCHEME_V2_ID) + v2_value

    # APK Signing Block:
    #   uint64 size_of_block (excluding this first 8 bytes)
    #   pairs...
    #   uint64 size_of_block (same)
    #   16-byte magic "APK Sig Block 42"
    size_of_block = len(pair) + 8 + 16
    signing_block = struct.pack("<Q", size_of_block) + pair + struct.pack("<Q", size_of_block) + APK_SIG_BLOCK_MAGIC

    # Update EOCD Central Directory offset
    new_cd_offset = cd_offset + len(signing_block)
    struct.pack_into("<I", eocd, 16, new_cd_offset)
    return sec1 + signing_block + sec3 + bytes(eocd)


# ============================================================================
# 5. Public Entrypoint
# ============================================================================

def build_signed_apk(
    portal_html: Path,
    destination: Path,
    package: str,
    label: str,
    version_code: int,
    *,
    version_name: str | None = None,
    base_apk: Path = BASE_SHELL_APK,
    expected_signer: str | None = None,
    signing_dir: Path | None = None,
) -> dict:
    """Build and v1+v2 sign an installable Android APK using pure Python stdlib only."""
    if not base_apk.is_file():
        raise PureApkError(f"缺少预编译基础壳模板：{base_apk}")
    if not portal_html.is_file():
        raise PureApkError(f"缺少课程 HTML：{portal_html}")

    vname = version_name or f"7.2.{version_code}"
    identity = load_or_create_pure_identity(signing_dir)
    if expected_signer and expected_signer.lower() != identity["cert_sha256"]:
        raise PureApkError("纯 Python 签名证书与上一版不一致，请恢复原签名配置。")

    html_bytes = portal_html.read_bytes()
    html_hash = sha256(html_bytes).hexdigest()

    # Collect entries from prebuilt base-shell.apk
    entries: list[tuple[str, bytes, int]] = []
    with ZipFile(base_apk, "r") as zf:
        for info in zf.infolist():
            if info.is_dir() or info.filename.startswith("META-INF/"):
                continue
            raw = zf.read(info.filename)
            if info.filename == "AndroidManifest.xml":
                raw = patch_axml_manifest(raw, package, label, version_code, vname)
                entries.append((info.filename, raw, ZIP_DEFLATED))
            elif info.filename == "resources.arsc":
                # Android 11+ mandates resources.arsc MUST be uncompressed & 4-byte aligned
                entries.append((info.filename, raw, ZIP_STORED))
            else:
                entries.append((info.filename, raw, info.compress_type))

    entries.append(("assets/course.html", html_bytes, ZIP_DEFLATED))
    v1_entries = _build_v1_files(entries, identity)
    all_entries = v1_entries + entries

    aligned_zip = _write_aligned_zip(all_entries)
    signed_apk = _apply_apk_v2_signature(aligned_zip, identity)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
        stage = Path(handle.name)
        handle.write(signed_apk)
    try:
        os.replace(stage, destination)
    finally:
        stage.unlink(missing_ok=True)

    # Read-back verification of embedded HTML
    with ZipFile(destination, "r") as zchk:
        if sha256(zchk.read("assets/course.html")).hexdigest() != html_hash:
            raise PureApkError("APK 内嵌 HTML 校验不一致。")

    return {
        "status": "ready",
        "engine": "pure-python-v1v2",
        "path": str(destination),
        "package": package,
        "version_code": version_code,
        "html_sha256": html_hash,
        "certificate_sha256": identity["cert_sha256"],
        "bytes": destination.stat().st_size,
    }

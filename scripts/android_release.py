"""Produce an offline Android companion from the exact published course HTML."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as XML
from zipfile import ZIP_DEFLATED, ZipFile

ANDROID = Path(__file__).resolve().parent.parent / "android"
ANDROID_NS = "http://schemas.android.com/apk/res/android"
PASSWORD_ENV = "QIMO_ANDROID_KEY_PASSWORD"
ALIAS = "qimo-reader"
MIN_API = 26
TARGET_API = 34


class AndroidBuildError(RuntimeError):
    """A recoverable failure of the Android output only."""


def _candidate_java_homes():
    seen = set()
    candidates = []
    env_home = os.environ.get("JAVA_HOME")
    if env_home:
        candidates.append(Path(env_home))
    if os.name == "nt":
        roots = [
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Java",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Eclipse Adoptium",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Android" / "Android Studio",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "JetBrains",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
        ]
        for base in roots:
            if not base.is_dir():
                continue
            for sub in (base / "jbr", base):
                if (sub / "bin").is_dir():
                    candidates.append(sub)
            try:
                for child in sorted(base.iterdir(), reverse=True):
                    if not child.is_dir():
                        continue
                    if (child / "jbr" / "bin").is_dir():
                        candidates.append(child / "jbr")
                    elif (child / "bin").is_dir():
                        candidates.append(child)
            except OSError:
                pass
    else:
        for base in (Path("/Library/Java/JavaVirtualMachines"), Path("/usr/lib/jvm"), Path.home() / ".sdkman/candidates/java"):
            if base.is_dir():
                for child in sorted(base.iterdir(), reverse=True):
                    for sub in (child / "Contents" / "Home", child):
                        if (sub / "bin").is_dir():
                            candidates.append(sub)
    for p in candidates:
        s = str(p)
        if s not in seen:
            seen.add(s)
            yield p


def java_tool(name):
    executable = name + (".exe" if os.name == "nt" else "")
    if os.environ.get("JAVA_HOME"):
        preferred = Path(os.environ["JAVA_HOME"]) / "bin" / executable
        if preferred.is_file():
            return str(preferred)
    found = shutil.which(executable)
    if found and Path(found).is_file():
        return str(found)
    for home in _candidate_java_homes():
        cand = home / "bin" / executable
        if cand.is_file():
            return str(cand)
    raise AndroidBuildError("未找到本机 JDK（可在安装 Android Studio 或任意 JDK 17+ 后自动启用 APK 打包）。")


def _version_key(name: str):
    return tuple(int(part) for part in re.findall(r"\d+", name)) or (0,)


def _candidate_sdk_roots():
    for var in ("QIMO_ANDROID_SDK", "ANDROID_HOME", "ANDROID_SDK_ROOT"):
        val = os.environ.get(var)
        if val:
            yield Path(val).expanduser()
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA")
        if local:
            yield Path(local) / "Android" / "Sdk"
        yield Path.home() / "AppData" / "Local" / "Android" / "Sdk"
    else:
        yield Path.home() / "Library" / "Android" / "sdk"
        yield Path.home() / "Android" / "Sdk"


def sdk_paths():
    suffix = ".exe" if os.name == "nt" else ""
    for sdk in _candidate_sdk_roots():
        bt_root = sdk / "build-tools"
        pl_root = sdk / "platforms"
        if not (bt_root.is_dir() and pl_root.is_dir()):
            continue
        bt_pick = None
        for bt in sorted((p for p in bt_root.iterdir() if p.is_dir()), key=lambda p: _version_key(p.name), reverse=True):
            items = [bt / ("aapt2" + suffix), bt / ("zipalign" + suffix),
                     bt / "lib" / "apksigner.jar", bt / "lib" / "d8.jar"]
            if all(x.is_file() for x in items):
                bt_pick = items
                break
        if not bt_pick:
            continue
        pl_pick = None
        for pl in sorted((p for p in pl_root.iterdir() if p.is_dir()), key=lambda p: _version_key(p.name), reverse=True):
            jar = pl / "android.jar"
            if jar.is_file():
                pl_pick = jar
                break
        if pl_pick:
            return [*bt_pick, pl_pick]
    raise AndroidBuildError("本机未检测到 Android SDK（build-tools 与 platforms），本次仅输出双端自适应 HTML。")


def config_path(value=None):
    return Path(value or os.environ.get("QIMO_ANDROID_SIGNING_CONFIG")
                or Path.home() / ".qimo-android" / "signing.json").expanduser().resolve()


def call(step, *args, env=None, cwd=None):
    try:
        run = subprocess.run([str(arg) for arg in args], env=env, cwd=cwd, stdin=subprocess.DEVNULL, check=False,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise AndroidBuildError(f"{step}无法运行或超时。") from error
    if run.returncode:
        raise AndroidBuildError(f"{step}失败（退出码 {run.returncode}）。")
    return run.stdout.decode("utf-8", errors="replace")


def load_signing():
    config = config_path()
    # Auto-bootstrap local course signing keystore on a brand-new machine when default config doesn't exist yet!
    if not config.is_file() and not os.environ.get("QIMO_ANDROID_SIGNING_CONFIG"):
        init_signing(config)
    try:
        spec = json.loads(config.read_text(encoding="utf-8"))
        key = (config.parent / spec["keystore"]).resolve(strict=True)
        password_file = (config.parent / spec["password_file"]).resolve(strict=True)
        password = password_file.read_text(encoding="utf-8").strip()
        if not key.is_file() or not password:
            raise ValueError()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise AndroidBuildError("读取 Android 签名配置失败，请检查本地签名目录。") from error
    return key, {**os.environ, PASSWORD_ENV: password}


def init_signing(value):
    config = config_path(value)
    folder = config.parent
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if config.exists() or (folder / "course.p12").exists() or (folder / "password").exists():
        raise AndroidBuildError("签名配置或材料已存在，请使用或恢复原签名身份。")
    tool = java_tool("keytool")
    with tempfile.TemporaryDirectory(prefix="signing-", dir=folder) as temporary:
        stage = Path(temporary)
        password = secrets.token_urlsafe(42)
        env = {**os.environ, PASSWORD_ENV: password}
        call("初始化签名", tool, "-genkeypair", "-alias", ALIAS, "-keyalg", "RSA", "-keysize", "3072",
             "-dname", "CN=Qimo Course Release", "-validity", "10000", "-storetype", "PKCS12",
             "-keystore", stage / "course.p12", "-storepass:env", PASSWORD_ENV, env=env)
        (stage / "password").write_text(password + "\n", encoding="utf-8")
        (stage / "signing.json").write_text(json.dumps({"keystore": "course.p12", "password_file": "password"}),
                                            encoding="utf-8")
        for source, destination in [(stage / "password", folder / "password"),
                                    (stage / "course.p12", folder / "course.p12"),
                                    (stage / "signing.json", config)]:
            if os.name != "nt":
                source.chmod(0o600)
            # Exclusive creation also guards against two simultaneous initializations.
            fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
            with os.fdopen(fd, "wb") as output, source.open("rb") as input_file:
                shutil.copyfileobj(input_file, output)


def android_manifest(package, label, code, *, has_icon=False, has_launch_theme=False):
    def attrs(**values):
        return {f"{{{ANDROID_NS}}}{name}": str(value) for name, value in values.items()}

    XML.register_namespace("android", ANDROID_NS)
    root = XML.Element("manifest", {"package": package, **attrs(versionCode=code, versionName=f"6.7.{code}")})
    XML.SubElement(root, "uses-sdk", attrs(minSdkVersion=MIN_API, targetSdkVersion=TARGET_API))
    app_attrs = dict(
        label=label,
        theme="@style/QimoLaunchTheme" if has_launch_theme else "@android:style/Theme.Material.Light.NoActionBar",
        allowBackup="false",
        usesCleartextTraffic="false",
        supportsRtl="true",
    )
    if has_icon:
        app_attrs["icon"] = "@mipmap/ic_launcher"
        app_attrs["roundIcon"] = "@mipmap/ic_launcher"
    application = XML.SubElement(root, "application", attrs(**app_attrs))
    activity = XML.SubElement(application, "activity", attrs(
        name="cn.qimo.reader.shell.CourseActivity", exported="true",
        configChanges="orientation|screenSize|keyboardHidden|screenLayout"))
    intent = XML.SubElement(activity, "intent-filter")
    XML.SubElement(intent, "action", attrs(name="android.intent.action.MAIN"))
    XML.SubElement(intent, "category", attrs(name="android.intent.category.LAUNCHER"))
    return XML.tostring(root, encoding="utf-8", xml_declaration=True)


def _ascii_safe_stage(path: Path, stage_root: Path, name: str) -> Path:
    """Return an ASCII-safe path for Windows aapt2/zipalign (which choke on CJK directory names)."""
    raw = str(path)
    if os.name != "nt" or raw.isascii():
        return path
    target = stage_root / name
    if path.is_dir():
        shutil.copytree(path, target, dirs_exist_ok=True)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return target


def release(portal, payload, code, expected_signer=None, *, engine="auto"):
    course_id = payload["id"]
    if not re.fullmatch(r"[a-f0-9]{24}", course_id) or not 1 <= code <= 2_100_000_000:
        raise AndroidBuildError("课程身份或 Android 版本号无效。")
    package = "cn.qimo.reader.c" + course_id
    destination = portal.with_name(portal.stem + f"-Android-{code}.apk")
    label = "复习官 · " + re.sub(r"[\x00-\x1f]", " ", str(payload["course"])).strip()[:50]

    use_pure = (engine == "pure")
    if engine == "auto":
        try:
            aapt, align, signer, _, platform = sdk_paths()
            java = java_tool("java")
            key, env = load_signing()
        except AndroidBuildError:
            use_pure = True
    elif engine == "sdk":
        aapt, align, signer, _, platform = sdk_paths()
        java = java_tool("java")
        key, env = load_signing()
    else:
        raise AndroidBuildError(f"不支持的 Android 打包引擎：{engine}")

    if use_pure:
        import pure_apk
        try:
            return pure_apk.build_signed_apk(
                Path(portal),
                destination,
                package,
                label,
                code,
                expected_signer=expected_signer,
            )
        except pure_apk.PureApkError as error:
            raise AndroidBuildError(str(error)) from error

    dex = ANDROID / "classes.dex"
    if not dex.is_file():
        raise AndroidBuildError("Skill 缺少 Android 壳，请重新导入完整 Skill ZIP。")
    # Windows indexers may hold staged resources briefly after publication.
    # A cleanup-only sharing violation must not invalidate a verified APK.
    with tempfile.TemporaryDirectory(prefix="qimo-apk-", ignore_cleanup_errors=True) as directory:
        root = Path(directory).resolve()

        def native(step, tool, *args):
            # Native Windows tools may reject absolute paths under a CJK user profile.
            local = [arg.relative_to(root) if isinstance(arg, Path) and arg.is_relative_to(root)
                     else arg for arg in args]
            call(step, tool, *local, cwd=root)

        manifest, raw, aligned, signed = (root / name for name in ("AndroidManifest.xml", "raw.apk", "aligned.apk", "signed.apk"))
        res_dir = ANDROID / "res"
        has_icon = (res_dir / "mipmap-xxxhdpi" / "ic_launcher.png").is_file()
        has_launch_theme = (res_dir / "values" / "styles.xml").is_file()
        manifest.write_bytes(android_manifest(package, label, code, has_icon=has_icon, has_launch_theme=has_launch_theme))
        safe_platform = _ascii_safe_stage(platform, root, "android.jar")
        link_args = ["link", "-I", safe_platform, "--manifest", manifest, "-o", raw]
        if has_icon or has_launch_theme:
            res_sig = sha256(b"".join(
                p.relative_to(res_dir).as_posix().encode() + p.read_bytes()
                for p in sorted(res_dir.rglob("*")) if p.is_file()
            )).hexdigest()[:16]
            cache_dir = Path(tempfile.gettempdir())
            cached_res = (cache_dir / f"qimo-res-{res_sig}.zip") if str(cache_dir).isascii() else None
            if cached_res and cached_res.is_file() and cached_res.stat().st_size > 100:
                res_zip = cached_res
            else:
                res_zip = root / "res.zip"
                safe_res = _ascii_safe_stage(res_dir, root, "res")
                native("编译 Android 封面图标与启动主题资源", aapt, "compile", "--dir", safe_res, "-o", res_zip)
                if cached_res:
                    try:
                        shutil.copy2(res_zip, cached_res.with_suffix(".tmp"))
                        os.replace(cached_res.with_suffix(".tmp"), cached_res)
                    except OSError:
                        pass
            link_args.extend(["-R", res_zip, "--auto-add-overlay"])
        native("生成 Android 清单", aapt, *link_args)
        with ZipFile(raw, "a", compression=ZIP_DEFLATED) as archive:
            archive.write(dex, "classes.dex")
            archive.write(portal, "assets/course.html")
        native("APK 对齐", align, "-f", "4", raw, aligned)
        call("APK 签名", java, "-jar", signer, "sign", "--ks", key, "--ks-key-alias", ALIAS,
             "--ks-pass", "env:" + PASSWORD_ENV, "--key-pass", "env:" + PASSWORD_ENV,
             "--v4-signing-enabled", "false", "--out", signed, aligned, env=env)
        verified = call("APK 签名验证", java, "-jar", signer, "verify", "--print-certs", signed)
        match = re.search(r"certificate SHA-256 digest:\s*([a-f0-9]{64})", verified, re.I)
        if not match:
            raise AndroidBuildError("APK 签名验证未返回证书 SHA-256。")
        certificate = match.group(1).lower()
        if expected_signer and expected_signer != certificate:
            raise AndroidBuildError("签名证书与本课上一版不一致，请恢复原签名配置。")
        html_hash = sha256(portal.read_bytes()).hexdigest()
        with ZipFile(signed) as archive:
            if sha256(archive.read("assets/course.html")).hexdigest() != html_hash:
                raise AndroidBuildError("APK 内课件与 HTML 不一致。")
        metadata = {"status": "ready", "engine": "android-sdk", "path": str(destination), "package": package,
                    "version_code": code, "html_sha256": html_hash,
                    "certificate_sha256": certificate, "bytes": signed.stat().st_size}
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
            stage_dst = Path(handle.name)
        try:
            shutil.copyfile(signed, stage_dst)
            os.replace(stage_dst, destination)
        finally:
            stage_dst.unlink(missing_ok=True)
        return metadata


def build_shell():
    _, _, _, d8, platform = sdk_paths()
    with tempfile.TemporaryDirectory(prefix="qimo-shell-", dir=ANDROID) as folder:
        root = Path(folder)
        classes = root / "classes"
        classes.mkdir()
        call("编译 Android 壳", java_tool("javac"), "-encoding", "UTF-8", "-source", "8", "-target", "8",
             "-classpath", platform, "-d", classes, ANDROID / "CourseActivity.java")
        sources = sorted(classes.rglob("*.class"))
        call("生成 DEX", java_tool("java"), "-cp", d8, "com.android.tools.r8.D8", "--release",
             "--min-api", MIN_API, "--lib", platform, "--output", root, *sources)
        os.replace(root / "classes.dex", ANDROID / "classes.dex")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init-signing").add_argument("--config", type=Path)
    commands.add_parser("build-shell")
    args = parser.parse_args()
    try:
        if args.command == "init-signing":
            init_signing(args.config)
            print("已建立本地课程签名身份。")
        else:
            build_shell()
            print("已编译 Android 壳。")
    except AndroidBuildError as error:
        parser.exit(1, f"{error}\n")

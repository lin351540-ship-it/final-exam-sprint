"""Comprehensive test suite for Final Exam Sprint Universal Agent Skill (v7.2)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import install  # noqa: E402
import pet_registry  # noqa: E402
import pure_apk  # noqa: E402
import skin_registry  # noqa: E402


class TestSkinsAndPetsRegistry(unittest.TestCase):
    def test_skins_registry_has_300_plus_multi_genre_skins(self):
        reg = skin_registry.load_skins()
        skins = reg["skins"]
        self.assertGreaterEqual(len(skins), 300, f"Expected >=300 skins, got {len(skins)}")
        cats = {s["category"] for s in skins}
        for req_cat in ("ai", "opensource", "anime_classic", "donghua", "us_tv", "anime", "studio"):
            self.assertIn(req_cat, cats, f"Missing required skin category {req_cat}")

        valid_pets = {p["id"] for p in pet_registry.build_pet_bundle()}
        valid_refs = {e["id"] for e in pet_registry.load_import_catalog().get("entries", [])}
        valid_targets = valid_pets | valid_refs
        safe_id_re = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")

        ids = set()
        for s in skins:
            sid = s["id"]
            self.assertRegex(sid, safe_id_re)
            self.assertNotIn(sid, ids, f"Duplicate skin id {sid}")
            ids.add(sid)
            self.assertTrue(s.get("light") and s.get("dark"), f"Skin {sid} missing light/dark palette")
            self.assertGreaterEqual(len(s.get("swatches", [])), 3, f"Skin {sid} missing swatches")
            rec = s.get("recommendedPet", "")
            if rec:
                self.assertIn(rec, valid_targets, f"Skin {sid} points to unknown pet/ref {rec}")

        for expected in (
            "gpt-emerald",
            "deepseek-whale",
            "claude-terracotta",
            "catppuccin",
            "tokyo-night",
            "frieren-journey",
            "cn-wushan-ink",
            "cn-fanren-hanli",
            "us-arcane-piltover",
            "us-breaking-bad",
        ):
            self.assertIn(expected, ids)

        css = skin_registry.build_skins_css()
        css_bytes = len(css.encode("utf-8"))
        self.assertLessEqual(css_bytes, 160 * 1024, f"Compiled skins CSS too large: {css_bytes} bytes")
        self.assertIn(":root[data-skin=catppuccin]", css)
        self.assertIn(":root[data-theme=dark][data-skin=frieren-journey]", css)
        self.assertIn(":root[data-skin=cn-wushan-ink]", css)
        self.assertIn(":root[data-skin-style=ink]", css)
        self.assertNotIn("http://", css)
        self.assertNotIn("https://", css)
        self.assertNotIn("//", css.replace("/*", "").replace("*/", ""))

    def test_pet_registry_has_dual_track_complete_rgba_webp_packs(self):
        pets = pet_registry.build_pet_bundle()
        self.assertGreaterEqual(len(pets), 21, f"Expected >=21 pet packs, found {len(pets)}")
        by_id = {p["id"]: p for p in pets}
        for oc_id in ("amber-muse", "emerald-core", "ojou-crimson"):
            self.assertIn(oc_id, by_id)
            self.assertEqual(by_id[oc_id]["category"], "mascot", f"Original OC {oc_id} must be anchored in mascot")
            self.assertEqual(by_id[oc_id]["sourceType"], "original-mascot")
        for ai_id in ("deep-whale", "grok-ani", "prism-twin"):
            self.assertIn(ai_id, by_id)
            self.assertEqual(by_id[ai_id]["category"], "ai")

        for pet in pets:
            self.assertIn(pet.get("category"), ("ai", "anime", "donghua", "us_tv", "mascot"))
            self.assertIn(pet.get("sourceType"), ("oss-community", "cc-licensed", "original-mascot"))
            self.assertTrue(pet.get("license"), f"Pet {pet['id']} missing license")
            self.assertTrue(pet.get("attribution"), f"Pet {pet['id']} missing attribution")
            ap = pet.get("audioProfile")
            self.assertIsInstance(ap, dict, f"Pet {pet['id']} missing audioProfile")
            self.assertIn(ap.get("waveform"), ("sine", "triangle", "square", "sawtooth"))
            for pose in ("idle", "study", "cheer", "celebrate"):
                uri = pet["sprites"].get(pose, "")
                self.assertTrue(
                    uri.startswith("data:image/webp;base64,"),
                    f"Pet {pet['id']} missing valid WebP pose {pose}",
                )
            self.assertTrue(pet["lines"].get("greetings"), f"Pet {pet['id']} missing greetings")

        self.assertGreaterEqual(len(pets), 250, f"Expected >=250 total companion pet packs, got {len(pets)}")
        cats_present = {p["category"] for p in pets}
        for req_cat in ("ai", "anime", "donghua", "us_tv", "mascot"):
            self.assertIn(req_cat, cats_present, f"Missing pet category {req_cat}")

        import game_art_registry  # noqa: E402
        ga = game_art_registry.build_game_art_bundle()
        self.assertGreaterEqual(len(ga), 20, f"Expected 20 commercial game art WebPs, got {len(ga)}")
        for req_art in (
            "balatro_table_bg", "cardduel_arena_bg", "towerdef_board_bg", "workshop_hall_bg",
            "card_back_nebula", "frame_r", "frame_sr", "frame_ssr",
            "tower_arrow", "tower_arcane", "tower_frost", "tower_aura",
            "mob_slime", "mob_imp", "mob_knight", "mob_boss",
            "badge_flame", "badge_bolt", "badge_shield", "badge_compass",
        ):
            self.assertIn(req_art, ga, f"Missing game art asset {req_art}")
            self.assertTrue(ga[req_art].startswith("data:image/webp;base64,"))

        raw_pets = json.dumps(pets, ensure_ascii=False)
        self.assertIsNone(re.search(r'https?://|"//', raw_pets, re.I))
        css = pet_registry.build_pets_css()
        self.assertIn(":root[data-pet=grok-ani]", css)
        self.assertIn(":root[data-pet=frieren-mage]", css)

    def test_official_import_catalog_compliance(self):
        cat = pet_registry.load_import_catalog()
        entries = cat.get("entries", [])
        self.assertGreaterEqual(len(entries), 17, f"Expected >=17 Track-2 AI-chan entries, got {len(entries)}")
        badges = pet_registry.build_ai_badges()
        self.assertGreaterEqual(len(badges), 15, f"Expected >=15 MIT AI badges, got {len(badges)}")
        for bid, uri in badges.items():
            self.assertTrue(uri.startswith("data:image/svg+xml;base64,"), f"Badge {bid} must be base64 SVG")
        for entry in entries:
            self.assertTrue(entry["id"].startswith("ref-"), f"Track-2 entry {entry['id']} must use ref-* prefix")
            self.assertTrue(entry.get("visualSummary"))
            self.assertTrue(entry.get("searchKeywords"))
            self.assertTrue(entry.get("licenseNotice"))
            self.assertIsInstance(entry.get("audioProfile"), dict)
            # Ensure no copyrighted Track-2 art folder was accidentally committed under assets/pets/
            self.assertFalse((REPO_ROOT / "assets" / "pets" / entry["id"]).exists())
        raw = json.dumps({"cat": cat, "badges": badges}, ensure_ascii=False)
        self.assertIsNone(re.search(r'https?://|"//', raw, re.I))


class TestZeroSdkPureApkEngine(unittest.TestCase):
    def test_pure_apk_builds_signed_v1_v2_archive_without_sdk(self):
        template = REPO_ROOT / "android" / "base-shell.apk"
        self.assertTrue(template.is_file(), "Missing android/base-shell.apk template")
        with tempfile.TemporaryDirectory(prefix="qimo-test-apk-") as tmp:
            tmp_path = Path(tmp)
            html = tmp_path / "demo.html"
            html.write_text("<!doctype html><html><body><h1>Demo</h1></body></html>", encoding="utf-8")
            out_apk = tmp_path / "demo-signed.apk"
            meta = pure_apk.build_signed_apk(
                portal_html=html,
                destination=out_apk,
                package="cn.qimo.reader.c1234567890abcdef12345678",
                label="期末复习官 · 测试课程",
                version_code=7,
                version_name="7.2.0",
                base_apk=template,
                signing_dir=tmp_path,
            )
            self.assertTrue(out_apk.is_file())
            self.assertEqual(meta["engine"], "pure-python-v1v2")
            self.assertEqual(len(meta["certificate_sha256"]), 64)

            raw = out_apk.read_bytes()
            self.assertIn(b"APK Sig Block 42", raw, "Missing APK Signature Scheme v2 Signing Block")
            with zipfile.ZipFile(out_apk, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("assets/course.html", names)
                self.assertIn("AndroidManifest.xml", names)
                self.assertIn("classes.dex", names)
                self.assertIn("META-INF/MANIFEST.MF", names)
                self.assertIn("META-INF/CERT.SF", names)
                self.assertIn("META-INF/CERT.RSA", names)
                arsc_info = zf.getinfo("resources.arsc")
                self.assertEqual(arsc_info.compress_type, zipfile.ZIP_STORED)


class TestUniversalInstaller(unittest.TestCase):
    def test_check_and_sandbox_install_uninstall(self):
        info = install.check_environment()
        self.assertTrue(info["python_ok"])
        self.assertTrue(info["zero_sdk_apk_ready"])
        self.assertTrue(info["skins_registry_ready"])
        self.assertGreaterEqual(info["skins_count"], 300)
        self.assertEqual(info["pet_packs"], len(pet_registry.build_pet_bundle()))
        with tempfile.TemporaryDirectory(prefix="qimo-test-inst-") as tmp:
            # Verify --check works cleanly from an external working directory
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "install.py"), "--check"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            dest = Path(tmp) / "skills"
            placed = install.install_to(dest, mode="copy")
            self.assertTrue((placed / "SKILL.md").is_file())
            self.assertTrue((placed / "android" / "base-shell.apk").is_file())
            self.assertTrue((placed / "scripts" / "pure_apk.py").is_file())
            self.assertFalse((placed / ".git").exists())
            self.assertTrue(install.uninstall_from(dest))
            self.assertFalse(placed.exists())


class TestOpenSourceHygieneAndPrivacy(unittest.TestCase):
    # Generic secret / absolute user-home path patterns (never hardcode real personal PII in public tests).
    PRIVACY_PATTERNS = (
        re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\"),
        re.compile(r"(?:/Users/|/home/)[A-Za-z0-9._-]+/"),
        re.compile(r"sk-[a-zA-Z0-9]{20,}"),
        re.compile(r"gh[pousr]_[a-zA-Z0-9]{20,}"),
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    )
    LEGACY_BRAND_PATTERNS = (
        re.compile(r"星小辰"),
        re.compile(r"weixin-art"),
        re.compile(r"report_final_files"),
    )

    def test_zero_personal_privacy_leaks_and_zero_legacy_branding(self):
        extra_env = os.environ.get("QIMO_PRIVACY_DENYLIST", "").strip()
        extra_patterns = [
            re.compile(re.escape(tok.strip()), re.I)
            for tok in extra_env.split(",")
            if tok.strip()
        ]
        all_patterns = (*self.PRIVACY_PATTERNS, *self.LEGACY_BRAND_PATTERNS, *extra_patterns)
        text_exts = {".py", ".md", ".json", ".html", ".css", ".js", ".yml", ".yaml", ".txt", ".xml"}
        hits = []
        for path in REPO_ROOT.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            if rel.startswith((".git/", "_briefs/")) or rel == "ORCA_DISPATCH_LOG.md":
                continue
            if path.suffix.lower() not in text_exts:
                continue
            if rel == "tests/test_universal_skill.py":
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pat in all_patterns:
                if pat.search(content):
                    hits.append(f"{rel} matched {pat.pattern}")
        self.assertEqual(hits, [], f"Found privacy or legacy brand leaks: {hits}")


class TestDemoCourseEndToEnd(unittest.TestCase):
    def test_demo_course_builds_html_and_apk_strict_quality_without_sdk(self):
        demo_mod_dir = REPO_ROOT / "examples" / "demo-course"
        if str(demo_mod_dir) not in sys.path:
            sys.path.insert(0, str(demo_mod_dir))
        import build_demo

        old_home = os.environ.pop("ANDROID_HOME", None)
        old_root = os.environ.pop("ANDROID_SDK_ROOT", None)
        try:
            with tempfile.TemporaryDirectory(prefix="qimo-demo-e2e-") as tmp:
                out_dir = Path(tmp) / "dist"
                res = build_demo.build_demo(out_dir, html_only=False)
                self.assertTrue(res["ok"])
                htmls = list(out_dir.glob("*.html"))
                apks = list(out_dir.glob("*.apk"))
                self.assertEqual(len(htmls), 1, f"Expected 1 HTML, got {htmls}")
                self.assertEqual(len(apks), 1, f"Expected 1 APK, got {apks}")
                html_text = htmls[0].read_text(encoding="utf-8")
                for marker in (
                    "appearance-studio-backdrop",
                    "deepseek-whale",
                    "catppuccin",
                    "frieren-journey",
                    "cn-wushan-ink",
                    "us-arcane-piltover",
                    "ed-torn-pet-img",
                    "__QIMO_EXTRA_GAMES__",
                    "__QIMO_AUDIO__",
                    "__QIMO_GAME_FX__",
                    "balatro_table_bg",
                    "cardduel_arena_bg",
                    "towerdef_board_bg",
                    "workshop_hall_bg",
                    "balatro",
                    "cardduel",
                    "towerdef",
                    "importCatalog",
                    "aiBadges",
                    "app-custom-pet-file",
                    "app-custom-pet-nobg",
                    "data:image/webp;base64,",
                    "data:image/svg+xml;base64,",
                ):
                    self.assertIn(marker, html_text, f"Rendered demo HTML missing {marker}")
                self.assertNotIn("星小辰", html_text)
                self.assertNotIn("TELEAGENT", html_text)
        finally:
            if old_home is not None:
                os.environ["ANDROID_HOME"] = old_home
            if old_root is not None:
                os.environ["ANDROID_SDK_ROOT"] = old_root


if __name__ == "__main__":
    unittest.main()

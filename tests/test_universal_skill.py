"""Comprehensive test suite for Final Exam Sprint Universal Agent Skill (v7.0)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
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
    def test_skins_registry_has_28_light_dark_skins(self):
        reg = skin_registry.load_skins()
        skins = reg["skins"]
        self.assertGreaterEqual(len(skins), 28, "Expected at least 28 gradient skins")
        ids = {s["id"] for s in skins}
        for expected in (
            "gpt-emerald",
            "deepseek-whale",
            "claude-terracotta",
            "gemini-prism",
            "grok-obsidian",
            "ojou-crimson",
            "catppuccin",
            "tokyo-night",
            "rose-pine",
            "kanagawa-wave",
            "frieren-journey",
            "violet-letter",
            "twilight-comet",
            "bocchi-livehouse",
            "miku-teal",
            "anya-eden",
            "cyberpunk-lucy",
            "eva-unit01",
            "starlight-glass",
            "sea-of-memory",
            "monochrome-ink",
        ):
            self.assertIn(expected, ids)
        css = skin_registry.build_skins_css()
        self.assertIn(":root[data-skin=catppuccin]", css)
        self.assertIn(":root[data-theme=dark][data-skin=frieren-journey]", css)
        self.assertNotIn("http://", css)
        self.assertNotIn("https://", css)

    def test_pet_registry_has_21_complete_rgba_webp_packs(self):
        pets = pet_registry.build_pet_bundle()
        self.assertGreaterEqual(len(pets), 21, f"Expected >=21 pet packs, found {len(pets)}")
        ids = {p["id"] for p in pets}
        for expected in (
            "lumina",
            "ojou-crimson",
            "deep-whale",
            "amber-muse",
            "emerald-core",
            "prism-twin",
            "grok-ani",
            "frieren-mage",
            "violet-doll",
            "bocchi-rock",
            "miku-diva",
            "anya-peanut",
            "twilight-comet",
            "lucy-netrunner",
            "haori-slayer",
            "eva-pilot",
            "kitsune-miko",
            "mochi-cat",
            "tomato-knight",
            "owl-scholar",
            "shiba-rocket",
        ):
            self.assertIn(expected, ids)
        for pet in pets:
            self.assertIn(pet.get("category"), ("ai", "anime", "mascot"))
            for pose in ("idle", "study", "cheer", "celebrate"):
                uri = pet["sprites"].get(pose, "")
                self.assertTrue(
                    uri.startswith("data:image/webp;base64,"),
                    f"Pet {pet['id']} missing valid WebP pose {pose}",
                )
            self.assertTrue(pet["lines"].get("greetings"), f"Pet {pet['id']} missing greetings")
        css = pet_registry.build_pets_css()
        self.assertIn(":root[data-pet=grok-ani]", css)
        self.assertIn(":root[data-pet=frieren-mage]", css)


class TestZeroSdkPureApkEngine(unittest.TestCase):
    def test_pure_apk_builds_signed_v1_v2_archive_without_sdk(self):
        template = REPO_ROOT / "android" / "base-shell.apk"
        self.assertTrue(template.is_file(), "Missing android/base-shell.apk template")
        with tempfile.TemporaryDirectory(prefix="qimo-test-apk-") as tmp:
            tmp_path = Path(tmp)
            html = tmp_path / "demo.html"
            html.write_text("<!doctype html><html><body><h1>Demo</h1></body></html>", encoding="utf-8")
            out_apk = tmp_path / "demo-signed.apk"
            key_path = tmp_path / "pure-signing.json"
            meta = pure_apk.build_signed_apk(
                portal_html=html,
                destination=out_apk,
                package="cn.qimo.reader.c1234567890abcdef12345678",
                label="期末复习官 · 测试课程",
                version_code=7,
                version_name="7.0.0",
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
        self.assertEqual(info["pet_packs"], 21)
        with tempfile.TemporaryDirectory(prefix="qimo-test-inst-") as tmp:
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
                self.assertIn("appearance-studio-backdrop", html_text)
                self.assertIn("deepseek-whale", html_text)
                self.assertIn("catppuccin", html_text)
                self.assertIn("frieren-journey", html_text)
                self.assertIn("ed-torn-pet-img", html_text)
                self.assertIn("__QIMO_EXTRA_GAMES__", html_text)
                self.assertIn("app-custom-pet-file", html_text)
                self.assertIn("data:image/webp;base64,", html_text)
                self.assertNotIn("星小辰", html_text)
                self.assertNotIn("TELEAGENT", html_text)
        finally:
            if old_home is not None:
                os.environ["ANDROID_HOME"] = old_home
            if old_root is not None:
                os.environ["ANDROID_SDK_ROOT"] = old_root


if __name__ == "__main__":
    unittest.main()

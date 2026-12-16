#!/usr/bin/env python3
"""Universal cross-agent installer for Final Exam Sprint Skill (v7.2.0).

Supports Claude Code, OpenAI Codex, Antigravity, Cursor, Windsurf, Hermes, OpenClaw, and TeleAgent.
Pure Python 3.10+ standard library — zero external dependencies.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys

SKILL_NAME = "final-exam-sprint"
REPO_ROOT = Path(__file__).resolve().parent

EXCLUDED_NAMES = {
    ".git",
    ".github",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".DS_Store",
    "Thumbs.db",
    "_briefs",
    "ORCA_DISPATCH_LOG.md",
    "tests",
    "docs",
}


def default_agent_dirs(home: Path | None = None) -> dict[str, Path]:
    base = Path(home) if home else Path.home()
    return {
        "claude": base / ".claude" / "skills",
        "codex": base / ".codex" / "skills",
        "antigravity": base / ".agents" / "skills",
        "cursor": base / ".cursor" / "skills",
        "windsurf": base / ".codeium" / "windsurf" / "skills",
        "hermes": base / ".hermes" / "skills",
        "openclaw": base / ".openclaw" / "skills",
        "teleagent": base / ".teleagent" / "skills",
    }


def _ignore_filter(directory: str, names: list[str]) -> set[str]:
    ignored = {n for n in names if n in EXCLUDED_NAMES or n.endswith(".pyc") or n.endswith(".pyo")}
    return ignored


def _assert_safe_target(target: Path) -> None:
    resolved_repo = REPO_ROOT.resolve()
    resolved_target = target.resolve()
    if (
        resolved_target == resolved_repo
        or resolved_repo in resolved_target.parents
        or resolved_target in resolved_repo.parents
    ):
        raise ValueError(f"Refusing to modify source repository path: {resolved_target}")


def install_to(dest_root: Path, *, mode: str = "copy", force: bool = True) -> Path:
    dest_root = dest_root.expanduser().resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    target = dest_root / SKILL_NAME
    _assert_safe_target(target)

    if target.exists() or target.is_symlink():
        if not force:
            raise FileExistsError(f"Target already exists: {target} (omit --no-force to overwrite)")
        if target.is_symlink() or target.is_file():
            target.unlink()
        else:
            shutil.rmtree(target)

    if mode == "symlink":
        target.symlink_to(REPO_ROOT, target_is_directory=True)
    else:
        shutil.copytree(REPO_ROOT, target, ignore=_ignore_filter)
    return target


def uninstall_from(dest_root: Path) -> bool:
    target = dest_root.expanduser().resolve() / SKILL_NAME
    _assert_safe_target(target)
    if not (target.exists() or target.is_symlink()):
        return False
    if target.is_symlink() or target.is_file():
        target.unlink()
    else:
        shutil.rmtree(target)
    return True


def check_environment(home: Path | None = None) -> dict:
    py_ok = sys.version_info >= (3, 10)
    apk_template = (REPO_ROOT / "android" / "base-shell.apk").is_file()
    skins_file = REPO_ROOT / "assets" / "skins" / "skins_registry.json"
    skins_ok = skins_file.is_file()
    skins_count = 0
    if skins_ok:
        try:
            raw_skins = json.loads(skins_file.read_text(encoding="utf-8-sig"))
            skins_count = len(raw_skins.get("skins", [])) if isinstance(raw_skins, dict) else 0
        except (OSError, ValueError):
            skins_count = 0
    pets_dir = REPO_ROOT / "assets" / "pets"
    pet_count = sum(1 for p in pets_dir.iterdir() if p.is_dir() and (p / "pet.json").is_file()) if pets_dir.is_dir() else 0
    agents = default_agent_dirs(home)
    installed = {k: (v / SKILL_NAME).exists() for k, v in agents.items()}
    return {
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "python_ok": py_ok,
        "zero_sdk_apk_ready": apk_template,
        "skins_registry_ready": skins_ok,
        "skins_count": skins_count,
        "pet_packs": pet_count,
        "installed_agents": installed,
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    agents = default_agent_dirs()
    parser = argparse.ArgumentParser(
        description="Install Final Exam Sprint Universal Agent Skill (v7.2.0) into any AI Agent."
    )
    parser.add_argument(
        "--agent",
        choices=[*agents.keys(), "all"],
        help="Target AI Agent to install into (or 'all' for every detected agent root).",
    )
    parser.add_argument(
        "--target",
        type=Path,
        help="Custom skills directory path (the skill will be placed at <target>/final-exam-sprint).",
    )
    parser.add_argument(
        "--mode",
        choices=("copy", "symlink"),
        default="copy",
        help="Install mode: copy files (default, safest) or symlink for live development.",
    )
    parser.add_argument("--check", action="store_true", help="Inspect Python, APK template, skins/pets & install status.")
    parser.add_argument("--uninstall", action="store_true", help="Remove installed skill from --agent or --target.")
    parser.add_argument("--no-force", action="store_true", help="Abort if destination already exists.")
    args = parser.parse_args(argv)

    if args.check:
        info = check_environment()
        print("Final Exam Sprint Universal Skill v7.2.0 — Environment Check")
        print(f"  Python        : {info['python_version']} ({'OK' if info['python_ok'] else 'NEED >=3.10'})")
        print(f"  Zero-SDK APK  : {'READY' if info['zero_sdk_apk_ready'] else 'MISSING android/base-shell.apk'}")
        print(f"  Skins Registry: {'READY' if info['skins_registry_ready'] else 'MISSING'} ({info['skins_count']} skins)")
        print(f"  Pet Packs     : {info['pet_packs']} installed in repo")
        print("  Agent Status  :")
        for name, present in info["installed_agents"].items():
            mark = "[INSTALLED]" if present else "[  ready  ]"
            print(f"    {mark} {name:<12} -> {agents[name] / SKILL_NAME}")
        return 0 if (info["python_ok"] and info["zero_sdk_apk_ready"] and info["skins_registry_ready"]) else 1

    destinations: list[tuple[str, Path]] = []
    if args.target:
        destinations.append(("custom", args.target))
    elif args.agent == "all":
        for name, path in agents.items():
            if path.parent.exists():
                destinations.append((name, path))
        if not destinations:
            destinations.append(("antigravity", agents["antigravity"]))
    elif args.agent:
        destinations.append((args.agent, agents[args.agent]))
    else:
        parser.print_help()
        return 2

    if args.uninstall:
        for name, dest in destinations:
            removed = uninstall_from(dest)
            status = "Removed" if removed else "Not installed"
            print(f"[{name}] {status}: {dest / SKILL_NAME}")
        return 0

    for name, dest in destinations:
        placed = install_to(dest, mode=args.mode, force=not args.no_force)
        print(f"[{name}] Installed ({args.mode}): {placed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

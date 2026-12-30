#!/usr/bin/env python3
"""Render genuine localized promotional PNGs using the private game's ScreenshotTour.
Run from the web repository:
  python tools/refresh-screenshots.py /path/to/marcianitos
On Linux: JDK 17, Android/Gradle dependencies, Mesa and xvfb-run.
On Windows/macOS: JDK 17, Android/Gradle dependencies and a graphical session.
No private source, credentials, or profile data is copied to the public repository.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
LANGS = ("en", "es", "fr", "de", "it", "pt", "id", "hi", "zh")
SHOTS = {"s13b": "gameplay", "s18j": "boss", "30_hangar": "hangar", "25_dificultad_3": "difficulty"}
FILTER = "^(" + "|".join(SHOTS) + ")$"

def png(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", data[16:24]) != (360, 780):
        raise RuntimeError(f"Unexpected image format or size: {path}")
    return data

def page_for(lang):
    return ROOT / ("index.html" if lang == "en" else lang + ".html")

def activate(lang):
    page = page_for(lang)
    content = page.read_text(encoding="utf-8")
    for marker in ("hero-media", "gallery-media"):
        match = re.search(r'<template id="' + marker + r'-template">(.*?)</template>', content, re.S)
        if not match:
            raise RuntimeError(f"Missing template {marker} in {page}")
        body = match.group(1)
        if f"assets/screenshots/{lang}/" not in body:
            raise RuntimeError(f"Incorrect locale in template {marker}: {page}")
        content, count = re.subn(
            r'<!-- ' + marker + r':start -->.*?<!-- ' + marker + r':end -->',
            lambda _: "<!-- " + marker + ":start -->" + body + "<!-- " + marker + ":end -->",
            content, count=1, flags=re.S,
        )
        if count != 1:
            raise RuntimeError(f"Missing marker {marker} in {page}")
    return content

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_repo", type=pathlib.Path)
    parser.add_argument("--languages", nargs="+", choices=LANGS, default=list(LANGS))
    parser.add_argument("--no-xvfb", action="store_true", help="Use an already running graphical display")
    args = parser.parse_args()
    game = args.game_repo.resolve()
    wrapper = game / ("gradlew.bat" if os.name == "nt" else "gradlew")
    if not wrapper.is_file():
        parser.error("Expected a local game checkout with the Gradle wrapper")
    use_xvfb = sys.platform.startswith("linux") and not args.no_xvfb
    if use_xvfb and not shutil.which("xvfb-run"):
        parser.error("Install xvfb or use --no-xvfb with a graphical display")
    if shutil.which("java") is None:
        parser.error("Java is not on PATH")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=game, text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=game, text=True).strip():
        parser.error("Game checkout contains tracked local changes; use a clean, known revision")
    manifest_path = ROOT / "assets" / "screenshots" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    new_images, new_pages = {}, {}
    with tempfile.TemporaryDirectory(prefix="marcianitos-web-") as tmp:
        tmp = pathlib.Path(tmp)
        for lang in dict.fromkeys(args.languages):
            folder = tmp / lang
            folder.mkdir()
            # Quote the output path inside Gradle's --args string, including on Windows.
            gradle_args = f'"{folder}" 360 780 "{FILTER}"'
            command = [str(wrapper), ":desktop:screenshots", "-Pidioma=" + lang, "--args=" + gradle_args]
            if use_xvfb:
                command = ["xvfb-run", "-a", "-s", "-screen 0 1280x1024x24"] + command
            subprocess.run(command, cwd=game, check=True)
            for key, name in SHOTS.items():
                data = png(folder / (key + ".png"))
                rel = f"assets/screenshots/{lang}/{name}.png"
                new_images[rel] = data
                manifest[rel] = {"language":lang, "source_commit":commit, "sha256":hashlib.sha256(data).hexdigest(),
                                 "width":360,"height":780,"source":"ScreenshotTour/"+key}
            new_pages[lang] = activate(lang)
        # Reject identical localized menu screens rather than publishing mixed language content.
        for shot in ("hangar", "difficulty"):
            hashes = [manifest[f"assets/screenshots/{lang}/{shot}.png"]["sha256"]
                      for lang in LANGS if f"assets/screenshots/{lang}/{shot}.png" in manifest]
            if len(hashes) != len(set(hashes)):
                raise RuntimeError(f"Duplicate {shot} images across locales; inspect localization")
        # No website files are changed until every requested capture has succeeded.
        for rel, data in new_images.items():
            dest = ROOT / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        for lang, content in new_pages.items():
            page_for(lang).write_text(content, encoding="utf-8")
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(new_images)} images generated from {commit}; visually inspect before git commit/push.")

if __name__ == "__main__":
    main()

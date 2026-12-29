#!/usr/bin/env python3
"""Regenerate genuine localized in-engine captures from a local private game checkout.
Usage: python3 tools/refresh-screenshots.py /path/to/marcianitos
Requires JDK, Android SDK/Gradle setup, xvfb-run (Linux) and Mesa.
Only approved promotional images are copied, never source code or credentials.
"""
import argparse, pathlib, re, shutil, subprocess, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
LANGS=("en","es","fr","de","it","pt","id","hi","zh")
SHOTS={"s13b":"gameplay","s18j":"boss","30_hangar":"hangar","25_dificultad_3":"difficulty"}
p=argparse.ArgumentParser()
p.add_argument("game_repo",type=pathlib.Path)
p.add_argument("--languages",nargs="+",choices=LANGS,default=list(LANGS))
p.add_argument("--no-xvfb",action="store_true",help="Use an already running graphical display")
args=p.parse_args()
game=args.game_repo.resolve()
if not (game/"gradlew").is_file(): p.error("Expected a local game checkout with gradlew")
if not args.no_xvfb and not shutil.which("xvfb-run"): p.error("Install xvfb or use --no-xvfb")
for lang in args.languages:
    with tempfile.TemporaryDirectory(prefix="marcianitos-"+lang+"-") as tmp:
        folder=pathlib.Path(tmp)
        # Exact ScreenshotTour keys, confirmed in game source. No clip flag.
        command=([] if args.no_xvfb else ["xvfb-run","-a"])+[str(game/"gradlew"),":desktop:screenshots","-Pidioma="+lang,"--args="+str(folder)+" 360 780 ^("+"|".join(SHOTS)+")$"]
        subprocess.run(command,cwd=game,check=True)
        for key in SHOTS:
            if not (folder/(key+".png")).is_file(): raise RuntimeError("Missing capture "+key+" in "+lang)
        target=ROOT/"assets"/"screenshots"/lang
        target.mkdir(parents=True,exist_ok=True)
        for key,name in SHOTS.items(): shutil.copyfile(folder/(key+".png"),target/(name+".png"))
        page=ROOT/("index.html" if lang=="en" else lang+".html")
        content=page.read_text(encoding="utf-8")
        for marker in ("hero-media","gallery-media"):
            match=re.search(r'<template id="'+marker+r'-template">(.*?)</template>',content,re.S)
            if not match: raise RuntimeError("Missing template "+marker+" in "+str(page))
            body=match.group(1)
            content,count=re.subn(r'<!-- '+marker+r':start -->.*?<!-- '+marker+r':end -->',lambda _: "<!-- "+marker+":start -->"+body+"<!-- "+marker+":end -->",content,count=1,flags=re.S)
            if count!=1: raise RuntimeError("Missing marker "+marker)
        page.write_text(content,encoding="utf-8")
        print(lang+": 4 original localized screenshots copied; inspect them visually before committing")

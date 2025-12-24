#!/usr/bin/env python3
import os, json
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from moviepy.editor import ImageClip, TextClip, CompositeVideoClip
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "data" / "bluest_wave_video_plan_with_prompts.csv"
REF_IMAGE = BASE / "refs" / "reference.png"
OUT_DIR = BASE / "out"
LOG_FILE = BASE / "logs" / "daily.log"
STATE_FILE = BASE / "state" / "last_run.json"

TZ = ZoneInfo("America/New_York")  # adjust if needed

def log(msg: str):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z")
    line = f"[{stamp}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def load_state():
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}

def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def generate_video(prompt: str, ref_image: Path, out_path: Path):
    """
    Generate a simple video with text overlay on reference image.
    For AI generation, replace with API calls to Gemini, Runway, etc.
    """
    try:
        # Create 10-second video from image
        clip = ImageClip(str(ref_image), duration=10)
        
        # Add text overlay
        txt_clip = TextClip(prompt, fontsize=50, color='white', 
                           font='Arial-Bold').set_position('center').set_duration(10)
        
        # Composite and write
        video = CompositeVideoClip([clip, txt_clip])
        video.write_videofile(str(out_path), fps=24, verbose=False, logger=None)
        video.close()
        
    except Exception as e:
        # Fallback: create simple colored video with text
        log(f"Fallback generation for {out_path.name}: {e}")
        
        # Create colored background
        img = Image.new('RGB', (1920, 1080), color='#1e3a8a')
        draw = ImageDraw.Draw(img)
        
        # Add text (simplified)
        draw.text((960, 540), prompt[:50], fill='white', anchor='mm')
        
        temp_img = out_path.with_suffix('.png')
        img.save(temp_img)
        
        # Convert to video
        clip = ImageClip(str(temp_img), duration=10)
        clip.write_videofile(str(out_path), fps=24, verbose=False, logger=None)
        clip.close()
        temp_img.unlink()  # cleanup

def main():
    load_dotenv(BASE / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        log("ERROR: GEMINI_API_KEY missing in .env")
        return

    if not CSV_PATH.exists():
        log(f"ERROR: Missing CSV: {CSV_PATH}")
        return
    if not REF_IMAGE.exists():
        log(f"ERROR: Missing reference image: {REF_IMAGE}")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now(TZ).date().isoformat()
    state = load_state()
    if state.get("last_date") == today:
        log(f"Already ran for {today}. Skipping.")
        return

    df = pd.read_csv(CSV_PATH)
    todays = df[df["date"] == today]
    if todays.empty:
        log(f"No rows for {today} in CSV. Marking done anyway.")
        state["last_date"] = today
        save_state(state)
        return

    log(f"Generating {len(todays)} clips for {today}...")

    ok = 0
    for _, row in todays.iterrows():
        out_path = OUT_DIR / str(row["file_name"])
        if out_path.exists() and out_path.stat().st_size > 0:
            log(f"SKIP exists: {out_path.name}")
            ok += 1
            continue

        prompt = str(row["prompt"])
        try:
            log(f"GEN: {out_path.name}")
            generate_video(prompt, REF_IMAGE, out_path)
            log(f"OK:  {out_path.name}")
            ok += 1
        except Exception as e:
            log(f"ERROR {out_path.name}: {e}")

    # Mark day complete only if all 3 (or all expected) are present
    if ok == len(todays):
        state["last_date"] = today
        save_state(state)
        log("All clips done. Marked day complete.")
    else:
        log("Not all clips completed. Not marking day complete (so you can retry).")

if __name__ == "__main__":
    main()

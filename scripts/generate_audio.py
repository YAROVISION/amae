import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile

import edge_tts

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_PATH = os.path.join(BASE_DIR, "audio_scripts_uk.json")
OVERRIDES_PATH = os.path.join(BASE_DIR, "scripts", "pronunciation_overrides.json")
AUDIO_DIR = os.path.join(BASE_DIR, "audio", "emotions")
MANIFEST_PATH = os.path.join(BASE_DIR, "audio", "manifest.json")

DEFAULT_VOICE = "uk-UA-PolinaNeural"
CONCURRENCY = 6


def apply_pronunciation(text: str, overrides: dict) -> str:
    # Apply longest keys first, case-insensitive where appropriate
    for src, dst in sorted(overrides.items(), key=lambda x: -len(x[0])):
        pattern = re.compile(r"(?<!\w)" + re.escape(src) + r"(?!\w)", re.IGNORECASE)

        def repl(m):
            orig = m.group(0)
            if orig[0].isupper():
                return dst[0].upper() + dst[1:]
            return dst[0].lower() + dst[1:]

        text = pattern.sub(repl, text)
    return text


def get_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return round(float(out), 1)


async def generate_one(sem, key, item, overrides, voice, force=False):
    slug = item["slug"]
    out_mp3 = os.path.join(AUDIO_DIR, f"{slug}.mp3")
    if not force and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 4000:
        return key, slug, get_duration(out_mp3), "cached"

    spoken_text = apply_pronunciation(item["text"], overrides)
    async with sem:
        last_err = None
        for attempt in range(3):
            try:
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                    tmp_path = tmp.name
                communicate = edge_tts.Communicate(spoken_text, voice=voice, rate="+0%")
                await communicate.save(tmp_path)
                # Compress to 48kbps mono + gentle loudness normalization for crisp voice
                subprocess.run(
                    [
                        "ffmpeg",
                        "-y",
                        "-loglevel",
                        "error",
                        "-i",
                        tmp_path,
                        "-ac",
                        "1",
                        "-ar",
                        "24000",
                        "-b:a",
                        "48k",
                        "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11",
                        out_mp3,
                    ],
                    check=True,
                )
                os.unlink(tmp_path)
                dur = get_duration(out_mp3)
                return key, slug, dur, "generated"
            except Exception as e:
                last_err = e
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
                await asyncio.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"Failed for {key}: {last_err}")


async def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    scripts = json.load(open(SCRIPTS_PATH, encoding="utf-8"))
    overrides = json.load(open(OVERRIDES_PATH, encoding="utf-8"))
    voice = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_VOICE
    force = "--force" in sys.argv

    sem = asyncio.Semaphore(CONCURRENCY)
    tasks = [
        generate_one(sem, k, v, overrides, voice, force=force)
        for k, v in sorted(scripts.items())
    ]

    manifest = {}
    done = 0
    total = len(tasks)
    for coro in asyncio.as_completed(tasks):
        key, slug, dur, status = await coro
        manifest[key] = {
            "slug": slug,
            "file": f"audio/emotions/{slug}.mp3",
            "duration": dur,
        }
        done += 1
        if done % 15 == 0 or done == total:
            print(f"Audio progress: {done}/{total} ({status}: {slug}, {dur}s)", flush=True)

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)

    total_dur = sum(v["duration"] for v in manifest.values())
    print(f"All {len(manifest)} audio guides ready! Total duration: {total_dur/60:.1f} min, avg: {total_dur/len(manifest):.1f}s")


if __name__ == "__main__":
    asyncio.run(main())

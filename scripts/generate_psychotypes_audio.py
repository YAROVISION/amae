import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile

import edge_tts

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PSYCHOTYPES_JSON = os.path.join(BASE_DIR, "psychotypes_content_uk.json")
AUDIO_DIR = os.path.join(BASE_DIR, "audio", "psychotypes")
MANIFEST_PATH = os.path.join(AUDIO_DIR, "manifest.json")

DEFAULT_VOICE = "uk-UA-PolinaNeural"

PRONUNCIATION_OVERRIDES = {
    "Істероїдний": "Істеро́їдний",
    "істероїдного": "істеро́їдного",
    "істероїд": "істеро́їд",
    "Епілептоїдний": "Епілепто́їдний",
    "епілептоїдний": "епілепто́їдний",
    "епілептоїда": "епілепто́їда",
    "Паранояльний": "Параноя́льний",
    "паранояльний": "параноя́льний",
    "параноял": "параноя́л",
    "Емотивний": "Емоти́вний",
    "емотива": "емоти́ва",
    "Шизоїдний": "Шизо́їдний",
    "шизоїдного": "шизо́їдного",
    "шизоїд": "шизо́їд",
    "Гіпертимний": "Гіперти́мний",
    "гіпертимний": "гіперти́мний",
    "гіпертим": "гіперти́м",
    "радикал": "радика́л",
    "радикала": "радика́ла",
}

AUDIO_SCRIPTS = {
    "hysteroid": (
        "Істероїдний радикал — самопрезентація та увага. "
        "У його основі слабка нервова система, яка швидко виснажується від монотонної рутини, "
        "тому головна стратегія — стати яскравою фігурою на спільному фоні й отримати доброзичливу увагу. "
        "Його суперсили — харизма, артистизм і блискуче перше враження. "
        "Ключ до спілкування: щиро відзначайте його унікальність і заслуги, бажано публічно, "
        "та уникайте сухого ігнорування чи публічної критики."
    ),
    "epileptoid": (
        "Епілептоїдний радикал — порядок, контроль і надійність. "
        "Інертна нервова система прагне розкласти світ по чітких полицях, захистити свою територію "
        "й спиратися на зрозумілі правила. "
        "Його суперсили — акуратність, реміснича точність, чесність у домовленостях і стійкість у кризі. "
        "Ключ до спілкування: говоріть конкретно, по суті й без зайвої води, "
        "поважайте особисті межі та попереджайте про зміни заздалегідь."
    ),
    "paranoid": (
        "Паранояльний радикал — велика ціль і перетворення реальності. "
        "Це сильна, витривала нервова система стратега і природженого лідера, "
        "який обирає масштабну мету й підпорядковує їй усі ресурси. "
        "Його суперсили — залізна воля, працездатність і здатність вести людей до великого результату. "
        "Ключ до спілкування: говоріть мовою спільних цілей і практичної користі для його справи, "
        "а не сперечайтеся в лоб."
    ),
    "emotive": (
        "Емотивний радикал — гармонія, емпатія та краса. "
        "Завдяки надтонкому емоційному сприйняттю емотив відчуває настрій інших без слів "
        "і прагне привести стосунки та простір довкола до тепла й злагоди. "
        "Його суперсили — щире співчуття, дипломатичність, естетичний смак і висока совісність. "
        "Ключ до спілкування: будьте максимально щирими, м'якими й тактовними — "
        "емотив миттєво відчуває і не сприймає фальш чи цинізм."
    ),
    "schizoid": (
        "Шизоїдний радикал — нестандартність і творчий пошук. "
        "Його особливе мислення виходить за межі звичних шаблонів, помічаючи приховані зв'язки й оригінальні ідеї. "
        "Його суперсили — потужна креативність, незалежність поглядів і здатність глибоко занурюватися у складні задачі. "
        "Ключ до спілкування: тримайте доброзичливу дистанцію, поважайте автономність і незвичний погляд "
        "та не тисніть суворими побутовими умовностями."
    ),
    "hyperthymic": (
        "Гіпертимний радикал — енергія, оптимізм і легкість у контакті. "
        "Сильна й високорухлива нервова система дарує невичерпний життєвий тонус, "
        "любов до руху, новизни й живого спілкування. "
        "Його суперсили — миттєва комунікабельність, гумор, стресостійкість і швидка адаптація до змін. "
        "Ключ до спілкування: підтримуйте легкий дружній темп, ставте короткі динамічні завдання "
        "та м'яко, але чітко тримайте особисті межі."
    ),
    "anxious": (
        "Тривожний радикал — безпека, обачність і вірність. "
        "Його захисна стратегія — заздалегідь помічати приховані ризики, усе перевірити "
        "й спиратися на надійні, перевірені алгоритми. "
        "Його суперсили — передбачливість, сумлінність і глибока відданість своїм людям після встановлення довіри. "
        "Ключ до спілкування: створюйте відчуття стабільності, пояснюйте кроки поступово "
        "й ніколи не кидайте його наодинці з раптовою невизначеністю."
    ),
}


def apply_pronunciation(text: str) -> str:
    for src, dst in sorted(PRONUNCIATION_OVERRIDES.items(), key=lambda x: -len(x[0])):
        pattern = re.compile(r"(?<!\w)" + re.escape(src) + r"(?!\w)")
        text = pattern.sub(dst, text)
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


async def generate_one(rid: str, text: str, voice: str, force: bool = False):
    out_mp3 = os.path.join(AUDIO_DIR, f"{rid}.mp3")
    if not force and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 4000:
        return rid, get_duration(out_mp3), "cached"

    spoken = apply_pronunciation(text)
    last_err = None
    for attempt in range(3):
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tmp_path = tmp.name
            communicate = edge_tts.Communicate(spoken, voice=voice, rate="+0%")
            await communicate.save(tmp_path)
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
            return rid, get_duration(out_mp3), "generated"
        except Exception as e:
            last_err = e
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)
            await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed for {rid}: {last_err}")


async def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    voice = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else DEFAULT_VOICE
    force = "--force" in sys.argv

    tasks = [generate_one(rid, txt, voice, force=force) for rid, txt in AUDIO_SCRIPTS.items()]
    results = await asyncio.gather(*tasks)

    manifest = {}
    for rid, dur, status in results:
        manifest[rid] = {
            "file": f"audio/psychotypes/{rid}.mp3",
            "duration": dur,
        }
        print(f"  {rid}: {dur}s ({status})")

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)

    total = sum(v["duration"] for v in manifest.values())
    print(f"Generated {len(manifest)} psychotype audio guides (total {total:.1f}s)")


if __name__ == "__main__":
    asyncio.run(main())

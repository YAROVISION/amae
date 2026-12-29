import json
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
from build_html_ukr import classification_data


def slugify_key(key: str) -> str:
    s = key.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def split_sentences(text: str) -> list[str]:
    # Split on sentence-ending punctuation followed by space
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def build_compact_script(title: str, origin: str, summary: str, history: str, manifestation: str) -> str:
    """Build a crisp ~25-30s Ukrainian audio guide (~50-75 words)."""
    # Clean parenthetical foreign script hints from title for smooth speech
    spoken_title = re.sub(r"\s*\([^)]*\)", "", title).strip()
    spoken_title = spoken_title.replace(" / ", ", або ")

    s_sents = split_sentences(summary)
    h_sents = split_sentences(history)
    m_sents = split_sentences(manifestation)

    # Avoid repeating title twice when summary starts with "<Title> — це ..."
    if s_sents and s_sents[0].lower().startswith(spoken_title.lower()):
        chosen = []
        word_count = 0
    else:
        chosen = [f"{spoken_title}."]
        word_count = len(spoken_title.split())

    # 1. Add summary (1-2 sentences, up to ~38 words)
    for sent in s_sents:
        wc = len(sent.split())
        if word_count + wc <= 42 or len(chosen) == 1:
            chosen.append(sent)
            word_count += wc
        else:
            break

    # 2. Add the most vivid historical/cultural fact sentence from history (target total 55-78 words)
    for sent in h_sents:
        wc = len(sent.split())
        if word_count + wc <= 78:
            chosen.append(sent)
            word_count += wc
        elif len(chosen) <= 2 and word_count + wc <= 90:
            chosen.append(sent)
            word_count += wc
            break
        else:
            break

    # 3. If still short (< 48 words), add first manifestation sentence
    if word_count < 48 and m_sents:
        if word_count + len(m_sents[0].split()) <= 85:
            chosen.append(m_sents[0])

    text = " ".join(chosen)
    # Remove stray quotes/brackets that sound awkward in TTS
    text = re.sub(r"\s*\([A-Za-zÀ-ž'\- ]+\)", "", text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text


def main():
    content = json.load(open(os.path.join(BASE_DIR, "emotions_content_uk.json"), encoding="utf-8"))
    scripts = {}
    word_counts = []

    for key, (_, _, ukr_title) in sorted(classification_data.items()):
        item = content[key]
        slug = slugify_key(key)
        text = build_compact_script(
            ukr_title,
            item["origin"],
            item["summary"],
            item["history"],
            item["manifestation"],
        )
        wc = len(text.split())
        word_counts.append(wc)
        scripts[key] = {
            "slug": slug,
            "title": ukr_title,
            "text": text,
            "words": wc,
        }

    out_path = os.path.join(BASE_DIR, "audio_scripts_uk.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(scripts, f, ensure_ascii=False, indent=2)

    avg_w = sum(word_counts) / len(word_counts)
    est_sec = avg_w / 140 * 60
    print(f"Generated {out_path} for {len(scripts)} emotions.")
    print(f"Word count: min={min(word_counts)}, avg={avg_w:.1f}, max={max(word_counts)} (~{est_sec:.0f} sec avg)")
    for sample_k in ["AMAE", "AWUMBUK", "ACEDIA", "RAGE"]:
        print(f"  [{sample_k}] ({scripts[sample_k]['words']}w): {scripts[sample_k]['text']}")


if __name__ == "__main__":
    main()

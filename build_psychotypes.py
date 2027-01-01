import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from theme_config import color_themes_js
from build_html_ukr import classification_data

PSYCHOTYPES_JSON = os.path.join(BASE_DIR, "psychotypes_content_uk.json")
OUT_HTML = os.path.join(BASE_DIR, "psychotypes.html")
IMAGES_DIR = os.path.join(BASE_DIR, "images", "psychotypes")
AUDIO_MANIFEST = os.path.join(BASE_DIR, "audio", "psychotypes", "manifest.json")

VALENCE_CODES = {
    "Позитивні": "pos",
    "Змішані": "mix",
    "Негативні": "neg",
}


def escape_html(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_psychotypes_page():
    with open(PSYCHOTYPES_JSON, encoding="utf-8") as f:
        data = json.load(f)

    meta = data["meta"]
    radicals = data["radicals"]
    pair_notes = data["pairNotes"]

    audio_manifest = {}
    if os.path.exists(AUDIO_MANIFEST):
        with open(AUDIO_MANIFEST, encoding="utf-8") as af:
            audio_manifest = json.load(af)

    # Enrich linked emotions + auto-detected portrait & audio guide
    for r in radicals:
        rid = r["id"]
        img_file = os.path.join(IMAGES_DIR, f"{rid}.webp")
        r["image"] = f"images/psychotypes/{rid}.webp" if os.path.exists(img_file) else None

        aud_info = audio_manifest.get(rid)
        if aud_info and os.path.exists(os.path.join(BASE_DIR, aud_info["file"])):
            r["audio"] = aud_info["file"]
            r["audioDuration"] = aud_info.get("duration")
        else:
            r["audio"] = None
            r["audioDuration"] = None

        enriched = []
        for emo_id in r["emotions"]:
            if emo_id in classification_data:
                _, val_name, ukr_title = classification_data[emo_id]
                enriched.append({
                    "id": emo_id,
                    "title": ukr_title,
                    "valence": VALENCE_CODES.get(val_name, "mix"),
                })
        r["emotionLinks"] = enriched

    # Build quick nav pills, compact cards, table rows, and select options
    quick_pills_html = ""
    cards_html = ""
    table_rows_html = ""
    select_opts_html = ""

    for r in radicals:
        rid = r["id"]
        num_str = f"0{r['num']}"
        acc = r["accent"]
        quick_pills_html += f'''
                    <button type="button" class="quick-pill" onclick="openRadical('{rid}')">
                        <span class="chip" style="--c: var(--{acc})"></span>
                        <span>{num_str}. {escape_html(r['shortName'])}</span>
                    </button>'''

        strengths_preview = " · ".join(r["tableSummary"]["driver"].split(", ")[:2])
        thumb_html = (
            f'<img src="{r["image"]}" alt="{escape_html(r["title"])}" class="radical-thumb" loading="lazy">'
            if r.get("image")
            else ""
        )
        audio_cue = ' · 🎧' if r.get("audio") else ''
        cards_html += f'''
                <button type="button" class="radical-card" data-id="{rid}" data-accent="{acc}" onclick="openRadical('{rid}')">
                    <div class="radical-card-top">
                        <span class="radical-num-badge" style="background: var(--{acc}); color: var(--{acc}-fg);">{num_str}</span>
                        <span class="radical-keyword">{escape_html(r['keyword'])}</span>
                    </div>
                    <div class="radical-card-head">
                        {thumb_html}
                        <h3 class="radical-title">{escape_html(r['title'])}</h3>
                    </div>
                    <p class="radical-teaser">{escape_html(r['teaser'])}</p>
                    <div class="radical-card-foot">
                        <span class="radical-driver">{escape_html(strengths_preview)}</span>
                        <span class="radical-open-cue">Досьє{audio_cue} →</span>
                    </div>
                </button>'''

        table_rows_html += f'''
                        <tr onclick="openRadical('{rid}')" tabindex="0" onkeydown="if(event.key==='Enter'||event.key===' '){{event.preventDefault();openRadical('{rid}');}}">
                            <td>
                                <span class="tbl-radical-cell">
                                    <span class="chip" style="--c: var(--{acc})"></span>
                                    <strong>{num_str}. {escape_html(r['shortName'])}</strong>
                                </span>
                            </td>
                            <td>{escape_html(r['tableSummary']['driver'])}</td>
                            <td>{escape_html(r['tableSummary']['marker'])}</td>
                            <td>{escape_html(r['tableSummary']['commKey'])}</td>
                        </tr>'''

        select_opts_html += f'''
                                <option value="{rid}"><span class="chip" style="--c: var(--{acc})"></span>{num_str}. {escape_html(r['title'])}</option>'''

    radicals_json = json.dumps(radicals, ensure_ascii=False)
    pair_notes_json = json.dumps(pair_notes, ensure_ascii=False)
    themes_js = color_themes_js()

    html = f'''<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>7 психотипів — Амае · Методика 7 радикалів Віктора Пономаренка</title>

    <!-- Open Graph Meta Tags -->
    <meta property="og:title" content="7 психотипів — Амае · Методика 7 радикалів">
    <meta property="og:description" content="Короткий практичний довідник 7 психотипів (радикалів) характеру за книгою Віктора Пономаренка з інтерактивним міксером поєднань і зв'язком із 154 емоціями.">
    <meta property="og:image" content="https://amae.topolevsky.cloud/og-image.jpg">
    <meta property="og:url" content="https://amae.topolevsky.cloud/psychotypes.html">
    <meta property="og:type" content="website">

    <link id="siteFavicon" rel="icon" type="image/svg+xml" href="favicon.svg">
    <link rel="alternate icon" type="image/jpeg" href="favicon.jpg">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;700&family=Manrope:wght@400;600;700;800&family=Unbounded:wght@600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            color-scheme: light;
            --ink: #141414;
            --muted: #55524f;
            --border: #141414;
            --shadow: #141414;
            --surface: #ffffff;
            --surface-rgb: 255, 255, 255;
            --surface-alt: #f4f3ef;
            --surface-alt-rgb: 244, 243, 239;
            --header-bg: rgba(255, 255, 255, 0.96);
            --teal: #1F665A;
            --teal-fg: #ffffff;
            --stone: #CDC6C3;
            --stone-fg: #141414;
            --stone-soft: #ebe7e5;
            --terracotta: #C35036;
            --terracotta-fg: #ffffff;
            --olive: #ABA56E;
            --olive-fg: #141414;
            --olive-soft: #e6e2cd;
            --moss: #5F5A10;
            --moss-fg: #ffffff;
            --bg-page: #faf8f6;
            --font-display: "Unbounded", system-ui, sans-serif;
            --font-body: "Manrope", system-ui, sans-serif;
            --font-mono: "JetBrains Mono", ui-monospace, monospace;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        html {{
            scroll-behavior: smooth;
        }}

        body {{
            background: var(--bg-page);
            color: var(--ink);
            font: 1rem/1.55 var(--font-body);
            padding: 0 clamp(1rem, 3.5vw, 2.5rem) 2.5rem;
            overflow-x: hidden;
            min-height: 100vh;
            transition: background-color 0.28s ease;
        }}

        :focus-visible {{
            outline: 4px solid var(--teal);
            outline-offset: 2px;
        }}

        h1, h2, h3, .brand-name, .radical-title, .ticket-rank {{
            font-family: var(--font-display);
            letter-spacing: -0.025em;
        }}

        .page-shell {{
            max-width: 72rem;
            margin: 0 auto;
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }}

        /* ================= SITE HEADER ================= */
        .site-header {{
            position: sticky;
            top: 0.75rem;
            z-index: 80;
            margin-top: 0.9rem;
            background: var(--header-bg);
            backdrop-filter: blur(8px);
            border: 2px solid var(--border);
            border-radius: 999px;
            box-shadow: 0 5px 0 var(--shadow);
            padding: 0.45rem 0.65rem 0.45rem 1.15rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
        }}

        .brand-btn {{
            all: unset;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.55rem;
            padding: 0.15rem 0.45rem 0.15rem 0.15rem;
            border-radius: 999px;
            text-decoration: none;
            color: var(--ink);
        }}

        .brand-mark {{
            width: 2.2rem;
            height: 2.2rem;
            flex-shrink: 0;
            display: block;
            transition: transform 0.2s ease;
        }}

        .brand-btn:hover .brand-mark {{
            transform: rotate(-6deg) scale(1.05);
        }}

        .brand-name {{
            font-weight: 800;
            font-size: 1.08rem;
            white-space: nowrap;
        }}

        .header-nav {{
            display: inline-flex;
            align-items: center;
            gap: 0.25rem;
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.22rem;
        }}

        .nav-tab {{
            font-family: var(--font-body);
            font-size: 0.86rem;
            font-weight: 800;
            color: var(--ink);
            background: transparent;
            border: 2px solid transparent;
            border-radius: 999px;
            padding: 0.42rem 0.9rem;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.38rem;
            transition: background 0.15s, color 0.15s;
            white-space: nowrap;
            text-decoration: none;
        }}

        .nav-tab:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .nav-tab.active {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .header-actions {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }}

        .theme-btn {{
            font-family: var(--font-body);
            font-size: 0.8rem;
            font-weight: 800;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.34rem 0.72rem;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.42rem;
            white-space: nowrap;
            transition: transform 0.12s, background 0.15s;
        }}

        .theme-btn:hover {{
            background: var(--olive-soft);
            transform: translateY(-1px);
        }}

        .theme-btn:active {{
            transform: translateY(2px);
        }}

        .theme-swatches {{
            display: inline-flex;
            align-items: center;
        }}

        .theme-swatches span {{
            width: 0.68rem;
            height: 0.68rem;
            border-radius: 50%;
            border: 1.5px solid var(--ink);
            margin-left: -3px;
        }}

        .theme-swatches span:first-child {{
            margin-left: 0;
        }}

        /* ================= HERO ================= */
        .hero {{
            padding: 1.35rem 0 0.5rem;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            gap: 1.15rem;
        }}

        .hero-eyebrow {{
            display: inline-flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            background: var(--olive);
            color: var(--olive-fg);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.28rem 0.9rem;
            font-family: var(--font-mono);
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
        }}

        h1 {{
            font-size: clamp(2.25rem, 6vw, 4.4rem);
            font-weight: 800;
            line-height: 1.02;
            color: var(--ink);
        }}

        .hero-desc {{
            font-size: 1.04rem;
            color: var(--muted);
            max-width: 48rem;
            line-height: 1.6;
        }}

        .axiom-box {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-left: 6px solid var(--teal);
            border-radius: 1.15rem;
            padding: 1rem 1.25rem;
            box-shadow: 0 4px 0 var(--shadow);
            font-size: 0.98rem;
            font-weight: 600;
            max-width: 50rem;
        }}

        .quick-pills {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 0.25rem;
        }}

        .quick-pill {{
            font-family: var(--font-body);
            font-size: 0.86rem;
            font-weight: 800;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.42rem 0.95rem;
            box-shadow: 0 3px 0 var(--shadow);
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            transition: transform 0.12s, background 0.15s;
        }}

        .quick-pill:hover {{
            background: var(--olive-soft);
            transform: translateY(-2px);
        }}

        .quick-pill:active {{
            transform: translateY(2px);
            box-shadow: 0 1px 0 var(--shadow);
        }}

        .chip {{
            display: inline-block;
            width: 0.85rem;
            height: 0.85rem;
            background: var(--c, var(--ink));
            border: 1.5px solid var(--ink);
            border-radius: 3px;
            vertical-align: middle;
            flex-shrink: 0;
        }}

        /* ================= 7 RADICALS SECTION ================= */
        .radicals-section {{
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 3.8vw, 2.75rem);
            background: var(--teal);
            color: var(--teal-fg);
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
            transition: background-color 0.28s ease, color 0.28s ease;
        }}

        .section-header-row {{
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            justify-content: space-between;
            gap: 0.85rem;
            border-bottom: 2px solid currentColor;
            padding-bottom: 1rem;
        }}

        .section-kicker {{
            display: block;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            opacity: 0.84;
            margin-bottom: 0.3rem;
            text-transform: uppercase;
        }}

        .section-title {{
            font-size: clamp(1.4rem, 3.2vw, 2.15rem);
            font-weight: 800;
            line-height: 1.1;
        }}

        .section-badge {{
            font-family: var(--font-mono);
            font-size: 0.82rem;
            font-weight: 700;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.28rem 0.85rem;
            box-shadow: 0 3px 0 var(--shadow);
        }}

        .radicals-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(min(100%, 19rem), 1fr));
            gap: 1rem;
        }}

        .radical-card {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1.2rem;
            padding: 1.2rem 1.3rem;
            box-shadow: 0 5px 0 var(--shadow);
            cursor: pointer;
            text-align: left;
            display: flex;
            flex-direction: column;
            gap: 0.7rem;
            transition: transform 0.14s ease, box-shadow 0.14s ease, background 0.14s ease;
        }}

        .radical-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 7px 0 var(--shadow);
            background: var(--olive-soft);
        }}

        .radical-card:active {{
            transform: translateY(2px);
            box-shadow: 0 2px 0 var(--shadow);
        }}

        .radical-card-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
        }}

        .radical-num-badge {{
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.16rem 0.65rem;
        }}

        .radical-keyword {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--muted);
            text-align: right;
        }}

        .radical-card-head {{
            display: flex;
            align-items: center;
            gap: 0.78rem;
        }}

        .radical-thumb {{
            width: 3.65rem;
            height: 3.65rem;
            border-radius: 0.9rem;
            object-fit: cover;
            object-position: center 20%;
            border: 2px solid var(--border);
            box-shadow: 0 3px 0 var(--shadow);
            flex-shrink: 0;
            background: var(--stone-soft);
        }}

        .radical-title {{
            font-size: 1.12rem;
            font-weight: 800;
            line-height: 1.2;
            color: var(--ink);
        }}

        .radical-teaser {{
            font-size: 0.91rem;
            line-height: 1.5;
            color: var(--muted);
            flex: 1;
        }}

        .radical-card:hover .radical-teaser {{
            color: var(--ink);
        }}

        .radical-card-foot {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            padding-top: 0.55rem;
            border-top: 1.5px dashed var(--border);
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
        }}

        .radical-driver {{
            color: var(--muted);
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .radical-open-cue {{
            color: var(--teal);
            white-space: nowrap;
        }}

        /* ================= INTERACTIVE COMBINATIONS MIXER ================= */
        .mixer-board {{
            background: var(--olive);
            color: var(--olive-fg);
            border: 2px solid var(--border);
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 4vw, 2.75rem);
            display: grid;
            grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr);
            gap: 1.75rem;
            align-items: start;
            transition: background-color 0.28s ease, color 0.28s ease;
        }}

        .mixer-controls {{
            display: flex;
            flex-direction: column;
            gap: 1.05rem;
        }}

        .mixer-controls h2 {{
            font-size: clamp(1.4rem, 3.2vw, 2.05rem);
            line-height: 1.1;
        }}

        .mixer-lead {{
            font-size: 0.96rem;
            opacity: 0.92;
            line-height: 1.55;
        }}

        .mixer-field label {{
            display: block;
            font-weight: 800;
            font-size: 0.88rem;
            margin-bottom: 0.45rem;
        }}

        .styled-select {{
            font: 700 0.94rem/1.3 var(--font-body);
            color: var(--ink);
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 999px;
            width: 100%;
            min-height: 3.3rem;
            padding: 0.55rem 1.2rem;
            box-shadow: 0 5px 0 var(--shadow);
            cursor: pointer;
        }}

        .styled-select .chip {{
            margin-right: 0.5rem;
        }}

        @supports (appearance: base-select) {{
            .styled-select,
            ::picker(select) {{
                appearance: base-select;
            }}
            .styled-select {{
                display: inline-flex;
                align-items: center;
            }}
            .styled-select > button {{
                all: unset;
                flex: 1;
                display: inline-flex;
                align-items: center;
                min-width: 0;
            }}
            .styled-select::picker-icon {{
                content: "";
                width: 0.52rem;
                height: 0.52rem;
                border: solid var(--ink);
                border-width: 0 2px 2px 0;
                rotate: 45deg;
                margin-left: 0.65rem;
                flex-shrink: 0;
                transition: rotate 0.2s;
            }}
            .styled-select:open::picker-icon {{
                rotate: 225deg;
            }}
            ::picker(select) {{
                border-radius: 1rem;
                background: var(--surface);
                color: var(--ink);
                border: 2px solid var(--border);
                padding: 0.35rem;
                margin-block: 6px;
                min-width: anchor-size(width);
                box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.22);
                opacity: 0;
                translate: 0 -6px;
                transition: opacity 0.2s, translate 0.2s, overlay 0.2s allow-discrete,
                    display 0.2s allow-discrete;
            }}
            :open::picker(select) {{
                opacity: 1;
                translate: 0;
            }}
            @starting-style {{
                :open::picker(select) {{
                    opacity: 0;
                    translate: 0 -6px;
                }}
            }}
            .styled-select option {{
                min-height: 2.7rem;
                padding: 0.45rem 0.7rem;
                border-radius: 0.6rem;
                cursor: pointer;
                border: 2px solid transparent;
                display: flex;
                align-items: center;
                font-weight: 600;
            }}
            .styled-select option::checkmark {{
                order: 1;
                margin-left: auto;
                padding-left: 0.75rem;
                content: "✓";
            }}
            .styled-select option:checked {{
                border-color: var(--teal);
                font-weight: 800;
            }}
            .styled-select option:hover,
            .styled-select option:focus-visible {{
                background: var(--olive-soft);
                outline: 0;
            }}
        }}

        .mixer-btn-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin-top: 0.2rem;
        }}

        .tactile-btn {{
            font-family: var(--font-body);
            font-size: 0.9rem;
            font-weight: 800;
            color: var(--teal-fg);
            background: var(--teal);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.62rem 1.2rem;
            box-shadow: 0 4px 0 var(--shadow);
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            transition: transform 0.14s, box-shadow 0.14s, background 0.14s;
            text-decoration: none;
        }}

        .tactile-btn:hover {{
            background: var(--moss);
            color: var(--moss-fg);
            transform: translateY(-2px);
            box-shadow: 0 6px 0 var(--shadow);
        }}

        .tactile-btn:active {{
            transform: translateY(2px);
            box-shadow: 0 2px 0 var(--shadow);
        }}

        .tactile-btn.secondary {{
            background: var(--surface);
            color: var(--ink);
        }}

        .tactile-btn.secondary:hover {{
            background: var(--surface-alt);
            color: var(--ink);
        }}

        .ticket {{
            background: var(--surface);
            color: var(--ink);
            border: 2px dashed var(--border);
            border-radius: 1.25rem;
            padding: clamp(1.25rem, 3.2vw, 2rem);
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }}

        .ticket-eyebrow {{
            font-family: var(--font-mono);
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--muted);
        }}

        .ticket-rank {{
            font-size: clamp(1.3rem, 3vw, 1.85rem);
            font-weight: 800;
            line-height: 1.15;
        }}

        .mixer-formula {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.75rem;
        }}

        .formula-box {{
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-radius: 0.9rem;
            padding: 0.8rem 0.95rem;
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
        }}

        .formula-label {{
            font-family: var(--font-mono);
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--muted);
        }}

        .formula-text {{
            font-size: 0.9rem;
            line-height: 1.48;
            font-weight: 600;
        }}

        .mixer-synergy {{
            background: var(--olive-soft);
            border: 2px dashed var(--moss);
            border-radius: 0.95rem;
            padding: 0.9rem 1.05rem;
            font-size: 0.95rem;
            line-height: 1.58;
        }}

        /* ================= COMPARISON CHEAT-SHEET TABLE ================= */
        .table-section {{
            background: var(--stone);
            color: var(--stone-fg);
            border: 2px solid var(--border);
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 3.8vw, 2.5rem);
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
        }}

        .table-wrap {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1.15rem;
            box-shadow: 0 5px 0 var(--shadow);
            overflow-x: auto;
        }}

        .cheat-table {{
            width: 100%;
            border-collapse: collapse;
            min-width: 40rem;
            font-size: 0.92rem;
        }}

        .cheat-table th {{
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            text-align: left;
            padding: 0.85rem 1rem;
            background: var(--surface-alt);
            border-bottom: 2px solid var(--border);
            color: var(--muted);
        }}

        .cheat-table td {{
            padding: 0.85rem 1rem;
            border-bottom: 1px solid var(--stone);
            vertical-align: top;
            line-height: 1.45;
        }}

        .cheat-table tbody tr {{
            cursor: pointer;
            transition: background 0.14s;
        }}

        .cheat-table tbody tr:last-child td {{
            border-bottom: 0;
        }}

        .cheat-table tbody tr:hover {{
            background: var(--olive-soft);
        }}

        .tbl-radical-cell {{
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            white-space: nowrap;
        }}

        /* ================= MODAL DOSSIER ================= */
        .modal-overlay {{
            position: fixed;
            inset: 0;
            background: rgba(20, 20, 20, 0.58);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 1rem;
            z-index: 120;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.2s ease;
            backdrop-filter: blur(4px);
        }}

        .modal-overlay.active {{
            opacity: 1;
            pointer-events: auto;
        }}

        .modal-box {{
            position: relative;
            background: var(--surface);
            color: var(--ink);
            border: 3px solid var(--border);
            border-radius: 1.75rem;
            box-shadow: 8px 8px 0 var(--shadow);
            max-width: 48rem;
            width: 100%;
            display: flex;
            flex-direction: column;
            transform: translateY(18px) scale(0.97);
            transition: transform 0.2s ease;
            max-height: 90vh;
            overflow: hidden;
        }}

        .modal-bg-art {{
            display: none;
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center 24%;
            z-index: 0;
            pointer-events: none;
            transition: transform 0.35s ease;
        }}

        .modal-box.has-bg-art .modal-bg-art {{
            display: block;
        }}

        .modal-box.has-bg-art::after {{
            content: "";
            position: absolute;
            inset: 0;
            z-index: 1;
            pointer-events: none;
            background: linear-gradient(
                to bottom,
                rgba(14, 14, 14, 0.16) 0%,
                rgba(14, 14, 14, 0.44) 36%,
                rgba(14, 14, 14, 0.72) 100%
            );
            transition: opacity 0.25s ease;
        }}

        .modal-box.peek-art::after {{
            opacity: 0;
        }}

        .modal-overlay.active .modal-box {{
            transform: translateY(0) scale(1);
        }}

        .modal-header-band {{
            position: relative;
            z-index: 2;
            padding: 1.35rem 1.75rem 1.3rem;
            border-bottom: 2px solid var(--border);
            background: var(--teal);
            color: var(--teal-fg);
            display: flex;
            flex-direction: column;
            gap: 0.7rem;
            transition: background 0.25s ease;
        }}

        .modal-box.has-bg-art .modal-header-band {{
            min-height: 11.2rem;
            padding-bottom: 0.9rem;
            justify-content: space-between;
            border-bottom: 0;
            background: transparent !important;
            color: #ffffff !important;
        }}

        .modal-box.has-bg-art .modal-header-band h2 {{
            color: #ffffff;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.68);
        }}

        .modal-header-bottom {{
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
            transition: opacity 0.22s ease;
        }}

        .modal-top-bar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
        }}

        .modal-top-right {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }}

        .modal-peek-btn {{
            display: none;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            background: rgba(var(--surface-rgb), 0.92);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.34rem 0.8rem;
            box-shadow: 0 3px 0 var(--shadow);
            cursor: pointer;
            transition: background 0.15s, color 0.15s, transform 0.12s;
        }}

        .modal-box.has-bg-art .modal-peek-btn {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }}

        .modal-peek-btn:hover,
        .modal-box.peek-art .modal-peek-btn {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-box.peek-art .modal-content-wrap,
        .modal-box.peek-art .modal-header-bottom {{
            opacity: 0;
            pointer-events: none;
        }}

        .modal-box.peek-art .modal-bg-art {{
            transform: scale(1.02);
        }}

        /* Tactile Audio Guide Player inside Modal */
        .audio-player {{
            display: none;
            align-items: center;
            gap: 0.65rem;
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.42rem 0.75rem 0.42rem 0.45rem;
            box-shadow: 0 3px 0 var(--shadow);
        }}

        .audio-player.visible {{
            display: flex;
        }}

        .modal-box.has-bg-art .audio-player {{
            background: rgba(16, 16, 16, 0.58);
            border-color: rgba(255, 255, 255, 0.45);
            box-shadow: 0 3px 0 rgba(0, 0, 0, 0.45);
            backdrop-filter: blur(6px);
            -webkit-backdrop-filter: blur(6px);
            color: #ffffff;
        }}

        .audio-play-btn {{
            font-family: var(--font-body);
            font-size: 0.82rem;
            font-weight: 800;
            background: var(--teal);
            color: var(--teal-fg);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.36rem 0.9rem;
            cursor: pointer;
            white-space: nowrap;
            transition: background 0.14s, color 0.14s, transform 0.1s;
        }}

        .audio-play-btn:hover {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
        }}

        .audio-play-btn:active {{
            transform: translateY(1px);
        }}

        .audio-seek {{
            flex: 1;
            min-width: 4rem;
            accent-color: var(--teal);
            cursor: pointer;
            height: 6px;
        }}

        .modal-box.has-bg-art .audio-seek {{
            accent-color: var(--olive);
        }}

        .audio-time {{
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            white-space: nowrap;
            opacity: 0.92;
        }}

        .audio-speed-btn {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            background: var(--surface);
            color: var(--ink);
            border: 1.5px solid var(--border);
            border-radius: 999px;
            padding: 0.2rem 0.5rem;
            cursor: pointer;
            white-space: nowrap;
        }}

        .audio-speed-btn:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-nav-arrows {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
        }}

        .modal-icon-btn {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 50%;
            width: 2.35rem;
            height: 2.35rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-size: 1.15rem;
            font-weight: 800;
            box-shadow: 0 3px 0 var(--shadow);
            transition: background 0.14s, color 0.14s;
        }}

        .modal-icon-btn:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-header-band h2 {{
            font-size: clamp(1.45rem, 3.6vw, 2.05rem);
            line-height: 1.1;
            color: inherit;
        }}

        .modal-meta-pills {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }}

        .modal-pill {{
            display: inline-flex;
            align-items: center;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.18rem 0.75rem;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
        }}

        .modal-content-wrap {{
            position: relative;
            z-index: 2;
            padding: 1.5rem 1.75rem 1.85rem;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
            transition: opacity 0.25s ease;
        }}

        .modal-box.has-bg-art .modal-content-wrap {{
            background: transparent;
            padding-top: 0.7rem;
            color: #ffffff;
        }}

        .modal-box.has-bg-art .dossier-label {{
            color: rgba(255, 255, 255, 0.88);
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.68);
        }}

        .modal-box.has-bg-art .dossier-summary {{
            color: #ffffff;
            text-shadow: 0 1px 8px rgba(0, 0, 0, 0.75);
        }}

        .modal-box.has-bg-art .dossier-neuro,
        .modal-box.has-bg-art .dossier-col-box,
        .modal-box.has-bg-art .comm-card {{
            background: rgba(16, 16, 16, 0.54);
            border-color: rgba(255, 255, 255, 0.34);
            color: #ffffff;
            text-shadow: 0 1px 3px rgba(0, 0, 0, 0.45);
            backdrop-filter: blur(5px);
            -webkit-backdrop-filter: blur(5px);
        }}

        .modal-box.has-bg-art .dossier-neuro {{
            border-left-color: var(--olive);
        }}

        .modal-box.has-bg-art .dossier-list {{
            background: rgba(16, 16, 16, 0.48);
            border: 1.5px solid rgba(255, 255, 255, 0.26);
            border-radius: 0.95rem;
            padding: 0.8rem 1rem;
            backdrop-filter: blur(5px);
            -webkit-backdrop-filter: blur(5px);
        }}

        .modal-box.has-bg-art .dossier-col-box .dossier-list {{
            background: transparent;
            border: 0;
            padding: 0;
            backdrop-filter: none;
            -webkit-backdrop-filter: none;
        }}

        .modal-box.has-bg-art .dossier-list li::before {{
            color: var(--olive);
        }}

        .modal-box.has-bg-art .dossier-col-box.risks li::before {{
            color: #ff9c85;
        }}

        .modal-box.has-bg-art .comm-card.do {{
            border-color: rgba(171, 165, 110, 0.7);
        }}

        .modal-box.has-bg-art .comm-card.dont {{
            border-color: rgba(255, 156, 133, 0.65);
        }}

        .modal-box.has-bg-art .emo-link-chip {{
            background: rgba(255, 255, 255, 0.92);
            color: #141414;
            border-color: #141414;
        }}

        .modal-box.has-bg-art .emo-link-chip:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .dossier-block {{
            display: flex;
            flex-direction: column;
            gap: 0.42rem;
        }}

        .dossier-label {{
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted);
        }}

        .dossier-summary {{
            font-size: 1.02rem;
            font-weight: 600;
            line-height: 1.62;
        }}

        .dossier-neuro {{
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-left: 6px solid var(--teal);
            border-radius: 0.9rem;
            padding: 0.75rem 1rem;
            font-size: 0.9rem;
            font-weight: 700;
        }}

        .dossier-list {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 0.48rem;
        }}

        .dossier-list li {{
            position: relative;
            padding-left: 1.2rem;
            font-size: 0.94rem;
            line-height: 1.52;
        }}

        .dossier-list li::before {{
            content: "▪";
            position: absolute;
            left: 0;
            top: 0;
            color: var(--teal);
            font-weight: 800;
        }}

        .dossier-two-col {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.85rem;
        }}

        .dossier-col-box {{
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-radius: 1rem;
            padding: 0.95rem 1.05rem;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }}

        .dossier-col-box.risks li::before {{
            color: var(--terracotta);
        }}

        .comm-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.85rem;
        }}

        .comm-card {{
            border: 2px dashed var(--border);
            border-radius: 1rem;
            padding: 0.9rem 1.05rem;
            font-size: 0.93rem;
            line-height: 1.55;
        }}

        .comm-card.do {{
            background: var(--olive-soft);
        }}

        .comm-card.dont {{
            background: var(--stone-soft);
        }}

        .emo-links-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .emo-link-chip {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.34rem 0.85rem;
            font-family: var(--font-body);
            font-size: 0.86rem;
            font-weight: 700;
            box-shadow: 0 3px 0 var(--shadow);
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 0.42rem;
            transition: background 0.14s, transform 0.12s;
        }}

        .emo-link-chip:hover {{
            background: var(--olive);
            color: var(--olive-fg);
            transform: translateY(-1px);
        }}

        .emo-dot {{
            width: 0.55rem;
            height: 0.55rem;
            border-radius: 2px;
            border: 1.5px solid var(--ink);
        }}

        /* ================= SITE FOOTER ================= */
        .site-footer {{
            margin-top: 1.25rem;
            background: #141414;
            color: #fff;
            border: 2px solid var(--border);
            border-radius: 1.75rem;
            padding: clamp(1.75rem, 4vw, 3rem);
            display: flex;
            flex-direction: column;
            gap: 2rem;
        }}

        .footer-grid {{
            display: grid;
            grid-template-columns: 1.35fr 1fr 1fr;
            gap: 2rem;
            align-items: start;
        }}

        .footer-col {{
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }}

        .footer-brand-row {{
            display: inline-flex;
            align-items: center;
            gap: 0.7rem;
        }}

        .footer-brand-mark {{
            width: 2.4rem;
            height: 2.4rem;
            flex-shrink: 0;
            display: block;
        }}

        .footer-brand {{
            font-family: var(--font-display);
            font-size: 1.4rem;
            font-weight: 800;
            color: var(--olive);
        }}

        .footer-quote {{
            font-size: 0.94rem;
            line-height: 1.6;
            color: var(--stone);
            border-left: 3px solid var(--terracotta);
            padding-left: 0.9rem;
        }}

        .footer-source {{
            font-size: 0.85rem;
            color: #a8a29e;
        }}

        .footer-heading {{
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--olive);
        }}

        .footer-links {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }}

        .footer-link-btn {{
            all: unset;
            cursor: pointer;
            font-size: 0.92rem;
            font-weight: 600;
            color: #f5f5f5;
            text-decoration: none;
            transition: color 0.15s;
        }}

        .footer-link-btn:hover {{
            color: var(--olive);
            text-decoration: underline;
        }}

        .footer-actions {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
        }}

        .footer-btn {{
            font-family: var(--font-body);
            font-size: 0.82rem;
            font-weight: 800;
            border: 2px solid var(--stone);
            border-radius: 999px;
            padding: 0.42rem 0.9rem;
            cursor: pointer;
            background: transparent;
            color: #fff;
            text-decoration: none;
            transition: background 0.15s, color 0.15s, border-color 0.15s;
        }}

        .footer-btn.accent {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
            border-color: var(--terracotta);
        }}

        .footer-btn:hover {{
            background: var(--olive);
            color: var(--olive-fg);
            border-color: var(--olive);
        }}

        .footer-bottom {{
            border-top: 1px solid #333;
            padding-top: 1.25rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            font-family: var(--font-mono);
            font-size: 0.76rem;
            color: var(--stone);
        }}

        .scroll-to-top {{
            position: fixed;
            bottom: 1.5rem;
            right: 1.5rem;
            width: 3.1rem;
            height: 3.1rem;
            border-radius: 50%;
            background: var(--teal);
            border: 2px solid var(--ink);
            color: var(--teal-fg);
            font-size: 1.25rem;
            font-weight: 800;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            opacity: 0;
            visibility: hidden;
            transition: opacity 0.2s, transform 0.2s, visibility 0.2s;
            z-index: 90;
            box-shadow: 0 4px 0 var(--ink);
        }}

        .scroll-to-top.visible {{
            opacity: 1;
            visibility: visible;
        }}

        /* ================= RESPONSIVE ================= */
        @media (max-width: 920px) {{
            .site-header {{
                border-radius: 1.35rem;
                padding: 0.65rem 0.85rem;
                flex-wrap: wrap;
            }}
            .header-nav {{
                order: 3;
                width: 100%;
                justify-content: space-between;
                overflow-x: auto;
            }}
            .nav-tab {{
                flex: 1;
                justify-content: center;
                padding: 0.45rem 0.45rem;
                font-size: 0.8rem;
            }}
            .mixer-board {{
                grid-template-columns: 1fr;
            }}
            .footer-grid {{
                grid-template-columns: 1fr;
            }}
        }}

        @media (max-width: 640px) {{
            .theme-label-text {{
                display: none;
            }}
            .dossier-two-col,
            .comm-grid,
            .mixer-formula {{
                grid-template-columns: 1fr;
            }}
            .modal-header-band {{
                padding: 1.15rem 1.25rem;
            }}
            .modal-content-wrap {{
                padding: 1.15rem 1.25rem 1.45rem;
            }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            html {{
                scroll-behavior: auto;
            }}
            *, ::picker(select) {{
                transition: none !important;
                animation: none !important;
            }}
        }}
    </style>
</head>
<body>
    <div class="page-shell">
        <!-- SITE HEADER -->
        <header class="site-header" id="top">
            <a href="index.html" class="brand-btn" aria-label="Амае — на головну">
                <svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true">
                    <defs>
                        <clipPath id="amae-logo-h">
                            <rect x="4" y="4" width="56" height="56" rx="17"/>
                        </clipPath>
                    </defs>
                    <g clip-path="url(#amae-logo-h)">
                        <rect x="4" y="4" width="56" height="56" fill="var(--olive)"/>
                        <circle cx="43" cy="22" r="10.5" fill="var(--terracotta)" stroke="#141414" stroke-width="3.5"/>
                        <path d="M 1 41 C 11 20, 29 21, 38 35 C 45 46, 54 44, 63 34 L 63 63 L 1 63 Z" fill="var(--teal)" stroke="#141414" stroke-width="3.5" stroke-linejoin="round"/>
                        <circle cx="22" cy="45" r="5.5" fill="var(--bg-page)" stroke="#141414" stroke-width="3.2"/>
                    </g>
                    <rect x="4" y="4" width="56" height="56" rx="17" fill="none" stroke="#141414" stroke-width="4"/>
                </svg>
                <span class="brand-name">Амае</span>
            </a>

            <nav class="header-nav" aria-label="Основна навігація">
                <a href="index.html" class="nav-tab">Енциклопедія</a>
                <a href="index.html#view-game" class="nav-tab">Грати</a>
                <a href="index.html#view-guide" class="nav-tab">Про книгу</a>
                <a href="psychotypes.html" class="nav-tab active" aria-current="page">Психотипи</a>
            </nav>

            <div class="header-actions">
                <button type="button" class="theme-btn" id="themeSwitchBtn" onclick="cycleTheme()" title="Натисни, щоб змінити кольорову тему">
                    <span class="theme-swatches" aria-hidden="true">
                        <span style="background: var(--teal)"></span>
                        <span style="background: var(--olive)"></span>
                        <span style="background: var(--terracotta)"></span>
                    </span>
                    <span class="theme-label-text" id="themeLabelText">Ботаніка</span>
                </button>
            </div>
        </header>

        <!-- HERO -->
        <main style="display: flex; flex-direction: column; gap: 1.5rem;">
            <section class="hero">
                <span class="hero-eyebrow">Практична характерологія · Віктор Пономаренко · 7 радикалів</span>
                <h1>7 психотипів</h1>
                <p class="hero-desc">Стислий практичний довідник за методикою <b>«7 радикалів»</b>. Характер кожної людини складається з поєднання базових психологічних рис — радикалів. Натисни на будь-який психотип, щоб відкрити повне досьє, правила спілкування й типові для нього емоції в «Амае».</p>
                <div class="axiom-box">«{escape_html(meta['core_axiom'])}»</div>
                <div class="quick-pills" aria-label="Швидкий вибір психотипу">{quick_pills_html}
                </div>
            </section>

            <!-- 7 COMPACT RADICAL CARDS -->
            <section id="radicals-list" class="radicals-section">
                <div class="section-header-row">
                    <div>
                        <span class="section-kicker">ДОСЬЄ ХАРАКТЕРІВ · НАТИСНИ НА КАРТКУ</span>
                        <h2 class="section-title">Сім базових радикалів</h2>
                    </div>
                    <span class="section-badge">7 психотипів</span>
                </div>
                <div class="radicals-grid">{cards_html}
                </div>
            </section>

            <!-- INTERACTIVE COMBINATIONS MIXER -->
            <section id="profile-mixer" class="mixer-board" aria-label="Міксер поєднань радикалів">
                <div class="mixer-controls">
                    <span class="section-kicker" style="opacity: 0.85;">ГЛАВА 9 · ПСИХОЛОГІЧНИЙ ПРОФІЛЬ</span>
                    <h2>Міксер поєднань</h2>
                    <p class="mixer-lead">{escape_html(meta['profile_rule'])}</p>

                    <div class="mixer-field">
                        <label for="baseRadicalSelect">1. Базовий радикал (задає головну ціль)</label>
                        <select id="baseRadicalSelect" class="styled-select" onchange="updateMixer()">
                            <button><selectedcontent></selectedcontent></button>{select_opts_html}
                        </select>
                    </div>

                    <div class="mixer-field">
                        <label for="extraRadicalSelect">2. Додатковий радикал (інструмент досягнення)</label>
                        <select id="extraRadicalSelect" class="styled-select" onchange="updateMixer()">
                            <button><selectedcontent></selectedcontent></button>{select_opts_html}
                        </select>
                    </div>

                    <div class="mixer-btn-row">
                        <button type="button" class="tactile-btn secondary" onclick="swapMixer()">⇄ Поміняти місцями</button>
                        <button type="button" class="tactile-btn" onclick="randomMixer()">Випадкова пара ↻</button>
                    </div>
                </div>

                <div class="ticket" id="mixerTicket">
                    <span class="ticket-eyebrow" id="mixerCodeEyebrow">ПРОФІЛЬ · 1 + 4</span>
                    <div class="ticket-rank" id="mixerTitle">—</div>
                    <div class="mixer-formula">
                        <div class="formula-box">
                            <span class="formula-label">Ціль (Базовий)</span>
                            <p class="formula-text" id="mixerGoalText"></p>
                        </div>
                        <div class="formula-box">
                            <span class="formula-label">Інструмент (Додатковий)</span>
                            <p class="formula-text" id="mixerToolText"></p>
                        </div>
                    </div>
                    <div class="mixer-synergy" id="mixerSynergyText"></div>
                    <div class="mixer-btn-row">
                        <button type="button" class="tactile-btn secondary" id="mixerOpenBaseBtn">Досьє базового →</button>
                        <button type="button" class="tactile-btn secondary" id="mixerOpenExtraBtn">Досьє додаткового →</button>
                    </div>
                </div>
            </section>

            <!-- CHEAT SHEET TABLE -->
            <section id="cheat-sheet" class="table-section">
                <div class="section-header-row">
                    <div>
                        <span class="section-kicker">ШПАРГАЛКА ДЛЯ ШВИДКОГО РОЗПІЗНАВАННЯ</span>
                        <h2 class="section-title">Усі 7 радикалів одним поглядом</h2>
                    </div>
                    <span class="section-badge">Клік по рядку → Досьє</span>
                </div>
                <div class="table-wrap">
                    <table class="cheat-table">
                        <thead>
                            <tr>
                                <th>Радикал</th>
                                <th>Головний драйвер</th>
                                <th>Візуальні маркери</th>
                                <th>Ключ до спілкування</th>
                            </tr>
                        </thead>
                        <tbody>{table_rows_html}
                        </tbody>
                    </table>
                </div>
            </section>
        </main>

        <!-- SITE FOOTER -->
        <footer class="site-footer">
            <div class="footer-grid">
                <div class="footer-col">
                    <div class="footer-brand-row">
                        <svg class="footer-brand-mark" viewBox="0 0 64 64" aria-hidden="true">
                            <defs>
                                <clipPath id="amae-logo-f">
                                    <rect x="4" y="4" width="56" height="56" rx="17"/>
                                </clipPath>
                            </defs>
                            <g clip-path="url(#amae-logo-f)">
                                <rect x="4" y="4" width="56" height="56" fill="var(--olive)"/>
                                <circle cx="43" cy="22" r="10.5" fill="var(--terracotta)" stroke="#141414" stroke-width="3.5"/>
                                <path d="M 1 41 C 11 20, 29 21, 38 35 C 45 46, 54 44, 63 34 L 63 63 L 1 63 Z" fill="var(--teal)" stroke="#141414" stroke-width="3.5" stroke-linejoin="round"/>
                                <circle cx="22" cy="45" r="5.5" fill="var(--bg-page)" stroke="#141414" stroke-width="3.2"/>
                            </g>
                            <rect x="4" y="4" width="56" height="56" rx="17" fill="none" stroke="#ffffff" stroke-width="3.5"/>
                        </svg>
                        <div class="footer-brand">Амае</div>
                    </div>
                    <p class="footer-quote">«Не існує якостей — однозначних переваг чи недоліків. Будь-яка риса стає перевагою, якщо використовується за призначенням».</p>
                    <p class="footer-source">Сторінку створено за книгою Віктора Пономаренка <b>«Практична характерологія. Методика 7 радикалів»</b>.</p>
                </div>

                <div class="footer-col">
                    <div class="footer-heading">Швидкий доступ</div>
                    <ul class="footer-links">
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('hysteroid')">01. Істероїдний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('epileptoid')">02. Епілептоїдний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('paranoid')">03. Паранояльний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('emotive')">04. Емотивний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('schizoid')">05. Шизоїдний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('hyperthymic')">06. Гіпертимний радикал</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="openRadical('anxious')">07. Тривожний радикал</button></li>
                    </ul>
                </div>

                <div class="footer-col">
                    <div class="footer-heading">Розділи Амае</div>
                    <div class="footer-actions">
                        <a href="index.html" class="footer-btn accent">154 емоції →</a>
                        <a href="index.html#view-game" class="footer-btn">Грати</a>
                        <button type="button" class="footer-btn" onclick="cycleTheme()">Змінити тему</button>
                        <button type="button" class="footer-btn" onclick="scrollToTop()">Нагору ↑</button>
                    </div>
                </div>
            </div>

            <div class="footer-bottom">
                <span>amae.topolevsky.cloud · 7 психотипів</span>
                <span>Синхронізовано з 12 темами «Амае»</span>
            </div>
        </footer>
    </div>

    <button type="button" id="scrollTopBtn" class="scroll-to-top" aria-label="Нагору" onclick="scrollToTop()">↑</button>

    <!-- MODAL RADICAL DOSSIER -->
    <div class="modal-overlay" id="radicalModal" onclick="closeModal()">
        <div class="modal-box" id="modalBox" role="dialog" aria-modal="true" aria-labelledby="modalTitle" onclick="event.stopPropagation()">
            <img id="modalBgArt" class="modal-bg-art" alt="">
            <div class="modal-header-band" id="modalHeaderBand">
                <div class="modal-top-bar">
                    <div class="modal-nav-arrows">
                        <button type="button" class="modal-icon-btn" aria-label="Попередній психотип" onclick="stepModal(-1)">←</button>
                        <button type="button" class="modal-icon-btn" aria-label="Наступний психотип" onclick="stepModal(1)">→</button>
                    </div>
                    <div class="modal-top-right">
                        <button type="button" class="modal-peek-btn" id="modalPeekBtn" onclick="toggleModalPeek()" title="Показати або сховати текст поверх портрета">👁 Портрет</button>
                        <button type="button" class="modal-icon-btn" aria-label="Закрити" onclick="closeModal()">×</button>
                    </div>
                </div>
                <div class="modal-header-bottom">
                    <h2 id="modalTitle">Назва радикала</h2>
                    <div class="modal-meta-pills">
                        <span class="modal-pill" id="modalCodePill">РАДИКАЛ 01</span>
                        <span class="modal-pill" id="modalKeywordPill">Ключова суть</span>
                    </div>
                </div>
            </div>
            <div class="modal-content-wrap" id="modalContentWrap">
                <div class="audio-player" id="modalAudioPlayer" role="region" aria-label="Аудіогід психотипу">
                    <button type="button" class="audio-play-btn" id="audioPlayBtn" onclick="toggleModalAudio()">▶ Прослухати</button>
                    <input type="range" id="audioSeek" class="audio-seek" min="0" max="100" value="0" aria-label="Перемотка аудіо" oninput="seekModalAudio(this.value)">
                    <span class="audio-time" id="audioTime">0:00 / 0:00</span>
                    <button type="button" class="audio-speed-btn" id="audioSpeedBtn" onclick="cycleAudioSpeed()" title="Швидкість відтворення">1×</button>
                    <audio id="dossierAudio" preload="none"></audio>
                </div>
                <div class="dossier-block">
                    <span class="dossier-label">1. Загальна характеристика</span>
                    <p class="dossier-summary" id="modalOverview"></p>
                    <div class="dossier-neuro" id="modalNeuro"></div>
                </div>

                <div class="dossier-block">
                    <span class="dossier-label">2. Як упізнати: зовнішність і простір</span>
                    <ul class="dossier-list" id="modalAppearance"></ul>
                </div>

                <div class="dossier-block">
                    <span class="dossier-label">3. Якості поведінки</span>
                    <div class="dossier-two-col">
                        <div class="dossier-col-box">
                            <span class="dossier-label">Суперсили</span>
                            <ul class="dossier-list" id="modalStrengths"></ul>
                        </div>
                        <div class="dossier-col-box risks">
                            <span class="dossier-label">Зони ризику</span>
                            <ul class="dossier-list" id="modalRisks"></ul>
                        </div>
                    </div>
                </div>

                <div class="dossier-block">
                    <span class="dossier-label">4. Задачі та ролі</span>
                    <div class="dossier-two-col">
                        <div class="dossier-col-box">
                            <span class="dossier-label">Де розквітає</span>
                            <ul class="dossier-list" id="modalBestTasks"></ul>
                        </div>
                        <div class="dossier-col-box risks">
                            <span class="dossier-label">Де вигоряє</span>
                            <ul class="dossier-list" id="modalAvoidTasks"></ul>
                        </div>
                    </div>
                </div>

                <div class="dossier-block">
                    <span class="dossier-label">5. Правила комунікації</span>
                    <div class="comm-grid">
                        <div class="comm-card do">
                            <span class="dossier-label" style="display:block; margin-bottom:0.3rem;">Як будувати довіру</span>
                            <span id="modalCommDo"></span>
                        </div>
                        <div class="comm-card dont">
                            <span class="dossier-label" style="display:block; margin-bottom:0.3rem;">Чого уникати</span>
                            <span id="modalCommDont"></span>
                        </div>
                    </div>
                </div>

                <div class="dossier-block">
                    <span class="dossier-label">6. Характерні емоції в «Амае» (натисни, щоб відкрити)</span>
                    <div class="emo-links-list" id="modalEmotionLinks"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        const RADICALS = {radicals_json};
        const RADICAL_MAP = Object.fromEntries(RADICALS.map(r => [r.id, r]));
        const PAIR_NOTES = {pair_notes_json};

        /* ================= SHARED 12 COLOR THEMES ================= */
        const THEME_STORAGE_KEY = 'amae_theme_idx_v1';
        const COLOR_THEMES = {themes_js};
        let currentThemeIdx = 0;

        function hexToRgb(hex) {{
            const h = hex.replace('#', '').trim();
            const full = h.length === 3 ? h.split('').map(c => c + c).join('') : h;
            const n = parseInt(full, 16);
            return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
        }}

        function getContrastFg(hex) {{
            const [r, g, b] = hexToRgb(hex).map(v => {{
                const s = v / 255;
                return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
            }});
            const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
            return lum > 0.30 ? '#141414' : '#ffffff';
        }}

        function mixColors(hexA, hexB, ratioB) {{
            const [r1, g1, b1] = hexToRgb(hexA);
            const [r2, g2, b2] = hexToRgb(hexB);
            const mr = Math.round(r1 + (r2 - r1) * ratioB);
            const mg = Math.round(g1 + (g2 - g1) * ratioB);
            const mb = Math.round(b1 + (b2 - b1) * ratioB);
            return `#${{[mr, mg, mb].map(v => v.toString(16).padStart(2, '0')).join('')}}`;
        }}

        function applyTheme(idx) {{
            currentThemeIdx = ((idx % COLOR_THEMES.length) + COLOR_THEMES.length) % COLOR_THEMES.length;
            const theme = COLOR_THEMES[currentThemeIdx];
            const [c1, c2, c3, c4, c5] = theme.colors;
            const isDark = Boolean(theme.dark);
            const root = document.documentElement.style;

            const bgPage = theme.pageBg || (isDark ? '#171516' : mixColors(c2, '#ffffff', 0.88));
            const darkSurface = isDark ? mixColors(bgPage, '#ffffff', 0.06) : '#ffffff';
            const darkSurfaceAlt = isDark ? mixColors(bgPage, '#ffffff', 0.11) : '#f4f3ef';
            const [sr, sg, sb] = hexToRgb(darkSurface);
            const [sar, sag, sab] = hexToRgb(darkSurfaceAlt);

            root.colorScheme = isDark ? 'dark' : 'light';
            root.setProperty('--ink', isDark ? '#F2EFED' : '#141414');
            root.setProperty('--muted', isDark ? c2 : '#55524f');
            root.setProperty('--border', isDark ? c2 : '#141414');
            root.setProperty('--shadow', isDark ? '#0a0909' : '#141414');
            root.setProperty('--surface', darkSurface);
            root.setProperty('--surface-rgb', `${{sr}}, ${{sg}}, ${{sb}}`);
            root.setProperty('--surface-alt', darkSurfaceAlt);
            root.setProperty('--surface-alt-rgb', `${{sar}}, ${{sag}}, ${{sab}}`);
            root.setProperty('--header-bg', isDark ? `rgba(${{sr}}, ${{sg}}, ${{sb}}, 0.94)` : 'rgba(255, 255, 255, 0.96)');

            root.setProperty('--teal', c1);
            root.setProperty('--teal-fg', getContrastFg(c1));
            root.setProperty('--stone', c2);
            root.setProperty('--stone-fg', getContrastFg(c2));
            root.setProperty('--stone-soft', isDark ? mixColors(c2, bgPage, 0.72) : mixColors(c2, '#ffffff', 0.58));
            root.setProperty('--terracotta', c3);
            root.setProperty('--terracotta-fg', getContrastFg(c3));
            root.setProperty('--olive', c4);
            root.setProperty('--olive-fg', getContrastFg(c4));
            root.setProperty('--olive-soft', isDark ? mixColors(c4, bgPage, 0.68) : mixColors(c4, '#ffffff', 0.62));
            root.setProperty('--moss', c5);
            root.setProperty('--moss-fg', getContrastFg(c5));
            root.setProperty('--bg-page', bgPage);

            const label = document.getElementById('themeLabelText');
            if (label) label.textContent = theme.name;
            const btn = document.getElementById('themeSwitchBtn');
            if (btn) btn.title = `Тема: ${{theme.name}} (${{currentThemeIdx + 1}}/${{COLOR_THEMES.length}}) — натисни для наступної`;

            const fav = document.getElementById('siteFavicon');
            if (fav) {{
                const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><clipPath id="c"><rect x="4" y="4" width="56" height="56" rx="17"/></clipPath></defs><g clip-path="url(#c)"><rect x="4" y="4" width="56" height="56" fill="${{c4}}"/><circle cx="43" cy="22" r="10.5" fill="${{c3}}" stroke="#141414" stroke-width="3.5"/><path d="M 1 41 C 11 20, 29 21, 38 35 C 45 46, 54 44, 63 34 L 63 63 L 1 63 Z" fill="${{c1}}" stroke="#141414" stroke-width="3.5" stroke-linejoin="round"/><circle cx="22" cy="45" r="5.5" fill="${{bgPage}}" stroke="#141414" stroke-width="3.2"/></g><rect x="4" y="4" width="56" height="56" rx="17" fill="none" stroke="#141414" stroke-width="4"/></svg>`;
                fav.href = 'data:image/svg+xml,' + encodeURIComponent(svg);
            }}

            try {{
                localStorage.setItem(THEME_STORAGE_KEY, String(currentThemeIdx));
            }} catch (_) {{}}
        }}

        function cycleTheme() {{
            applyTheme(currentThemeIdx + 1);
        }}

        try {{
            const savedTheme = parseInt(localStorage.getItem(THEME_STORAGE_KEY) || '0', 10);
            if (!Number.isNaN(savedTheme) && savedTheme >= 0 && savedTheme < COLOR_THEMES.length) {{
                currentThemeIdx = savedTheme;
            }}
        }} catch (_) {{}}
        applyTheme(currentThemeIdx);

        /* ================= MODAL DOSSIER ================= */
        let activeRadicalIdx = -1;

        function fillList(elId, items) {{
            const ul = document.getElementById(elId);
            ul.innerHTML = '';
            items.forEach(txt => {{
                const li = document.createElement('li');
                li.textContent = txt;
                ul.appendChild(li);
            }});
        }}

        function openRadical(id) {{
            const idx = RADICALS.findIndex(r => r.id === id);
            if (idx === -1) return;
            activeRadicalIdx = idx;
            const r = RADICALS[idx];

            const modalBox = document.getElementById('modalBox');
            const bgArt = document.getElementById('modalBgArt');
            const peekBtn = document.getElementById('modalPeekBtn');
            modalBox.classList.remove('peek-art');
            if (peekBtn) peekBtn.textContent = '👁 Портрет';

            if (r.image) {{
                bgArt.src = r.image;
                bgArt.alt = r.title;
                modalBox.classList.add('has-bg-art');
            }} else {{
                bgArt.removeAttribute('src');
                bgArt.alt = '';
                modalBox.classList.remove('has-bg-art');
            }}

            setupModalAudio(r);

            const band = document.getElementById('modalHeaderBand');
            band.style.background = `var(--${{r.accent}})`;
            band.style.color = `var(--${{r.accent}}-fg)`;

            document.getElementById('modalTitle').textContent = r.title;
            document.getElementById('modalCodePill').textContent = `РАДИКАЛ 0${{r.num}}`;
            document.getElementById('modalKeywordPill').textContent = r.keyword;
            document.getElementById('modalOverview').textContent = r.overview;
            document.getElementById('modalNeuro').textContent = `Нервова основа: ${{r.nervousSystem}}`;

            fillList('modalAppearance', r.appearance);
            fillList('modalStrengths', r.strengths);
            fillList('modalRisks', r.risks);
            fillList('modalBestTasks', r.bestTasks);
            fillList('modalAvoidTasks', r.avoidTasks);

            document.getElementById('modalCommDo').textContent = r.communication.do;
            document.getElementById('modalCommDont').textContent = r.communication.dont;

            const linksWrap = document.getElementById('modalEmotionLinks');
            linksWrap.innerHTML = '';
            (r.emotionLinks || []).forEach(em => {{
                const a = document.createElement('a');
                a.className = 'emo-link-chip';
                a.href = `index.html#emotion=${{encodeURIComponent(em.id)}}`;
                const dotColor = em.valence === 'pos' ? 'var(--teal)' : (em.valence === 'neg' ? 'var(--terracotta)' : 'var(--olive)');
                a.innerHTML = `<span class="emo-dot" style="background:${{dotColor}}"></span>`;
                a.appendChild(document.createTextNode(em.title));
                linksWrap.appendChild(a);
            }});

            document.getElementById('radicalModal').classList.add('active');
            document.getElementById('modalContentWrap').scrollTop = 0;
            document.body.style.overflow = 'hidden';
        }}

        function toggleModalPeek() {{
            const modalBox = document.getElementById('modalBox');
            const peekBtn = document.getElementById('modalPeekBtn');
            const isPeeking = modalBox.classList.toggle('peek-art');
            if (peekBtn) peekBtn.textContent = isPeeking ? '✕ Текст' : '👁 Портрет';
        }}

        function stepModal(delta) {{
            if (activeRadicalIdx < 0) return;
            const next = (activeRadicalIdx + delta + RADICALS.length) % RADICALS.length;
            openRadical(RADICALS[next].id);
        }}

        function closeModal() {{
            stopModalAudio();
            document.getElementById('radicalModal').classList.remove('active');
            document.getElementById('modalBox').classList.remove('peek-art');
            document.body.style.overflow = '';
            activeRadicalIdx = -1;
        }}

        /* ================= MANUAL-START AUDIO GUIDE PLAYER ================= */
        const AUDIO_SPEEDS = [1, 1.25, 1.5];
        let audioSpeedIdx = 0;
        let currentAudioSrc = null;

        function fmtAudioTime(sec) {{
            if (!Number.isFinite(sec) || sec < 0) return '0:00';
            const m = Math.floor(sec / 60);
            const s = Math.floor(sec % 60);
            return `${{m}}:${{String(s).padStart(2, '0')}}`;
        }}

        function stopModalAudio() {{
            const audio = document.getElementById('dossierAudio');
            if (!audio) return;
            audio.pause();
            audio.currentTime = 0;
            const btn = document.getElementById('audioPlayBtn');
            if (btn) btn.textContent = '▶ Прослухати';
            const seek = document.getElementById('audioSeek');
            if (seek) seek.value = 0;
        }}

        function setupModalAudio(r) {{
            stopModalAudio();
            const wrap = document.getElementById('modalAudioPlayer');
            const audio = document.getElementById('dossierAudio');
            const timeEl = document.getElementById('audioTime');
            if (r && r.audio) {{
                currentAudioSrc = r.audio;
                audio.removeAttribute('src');
                audio.load();
                const dur = r.audioDuration ? fmtAudioTime(r.audioDuration) : '0:30';
                timeEl.textContent = `0:00 / ${{dur}}`;
                wrap.classList.add('visible');
            }} else {{
                currentAudioSrc = null;
                wrap.classList.remove('visible');
            }}
        }}

        function toggleModalAudio() {{
            const audio = document.getElementById('dossierAudio');
            const btn = document.getElementById('audioPlayBtn');
            if (!audio || !currentAudioSrc) return;

            if (audio.paused) {{
                if (!audio.getAttribute('src')) {{
                    audio.src = currentAudioSrc;
                    audio.playbackRate = AUDIO_SPEEDS[audioSpeedIdx];
                }}
                audio.play().then(() => {{
                    btn.textContent = '⏸ Пауза';
                }}).catch(() => {{}});
            }} else {{
                audio.pause();
                btn.textContent = '▶ Прослухати';
            }}
        }}

        function seekModalAudio(pct) {{
            const audio = document.getElementById('dossierAudio');
            if (!audio || !Number.isFinite(audio.duration) || audio.duration <= 0) return;
            audio.currentTime = (Number(pct) / 100) * audio.duration;
        }}

        function cycleAudioSpeed() {{
            audioSpeedIdx = (audioSpeedIdx + 1) % AUDIO_SPEEDS.length;
            const rate = AUDIO_SPEEDS[audioSpeedIdx];
            const audio = document.getElementById('dossierAudio');
            if (audio) audio.playbackRate = rate;
            document.getElementById('audioSpeedBtn').textContent = `${{rate}}×`;
        }}

        (function bindAudioEvents() {{
            const audio = document.getElementById('dossierAudio');
            if (!audio) return;
            audio.addEventListener('timeupdate', () => {{
                const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 0;
                const seek = document.getElementById('audioSeek');
                if (dur > 0) seek.value = Math.round((audio.currentTime / dur) * 100);
                document.getElementById('audioTime').textContent = `${{fmtAudioTime(audio.currentTime)}} / ${{fmtAudioTime(dur)}}`;
            }});
            audio.addEventListener('ended', () => {{
                document.getElementById('audioPlayBtn').textContent = '▶ Слухати ще';
                document.getElementById('audioSeek').value = 0;
                audio.currentTime = 0;
            }});
        }})();

        document.addEventListener('keydown', (e) => {{
            if (activeRadicalIdx < 0) return;
            if (e.key === 'Escape') closeModal();
            else if (e.key === 'ArrowRight') stepModal(1);
            else if (e.key === 'ArrowLeft') stepModal(-1);
        }});

        /* ================= INTERACTIVE COMBINATIONS MIXER ================= */
        function updateMixer() {{
            const baseId = document.getElementById('baseRadicalSelect').value;
            const extraId = document.getElementById('extraRadicalSelect').value;
            const base = RADICAL_MAP[baseId];
            const extra = RADICAL_MAP[extraId];
            if (!base || !extra) return;

            if (base.id === extra.id) {{
                document.getElementById('mixerCodeEyebrow').textContent = `ЧИСТИЙ АКЦЕНТОВАНИЙ ПРОФІЛЬ · 0${{base.num}}`;
                document.getElementById('mixerTitle').textContent = `Яскраво виражений ${{base.shortName.toLowerCase()}}`;
                document.getElementById('mixerGoalText').textContent = `Прагне ${{base.goalText}}.`;
                document.getElementById('mixerToolText').textContent = `Спирається насамперед на ${{base.toolText}}.`;
                document.getElementById('mixerSynergyText').textContent =
                    `Коли один радикал помітно переважає без противаги інших, його сильні сторони проявляються максимально яскраво, але й зони ризику оголюються швидше. Спробуй додати другий радикал, щоб побачити, як характер стає гнучкішим і збалансованішим.`;
            }} else {{
                const key = `${{base.id}}+${{extra.id}}`;
                const curated = PAIR_NOTES[key];
                document.getElementById('mixerCodeEyebrow').textContent = `ЦИФРОВИЙ КОД ПРОФІЛЮ · ${{base.num}}, ${{extra.num}}`;
                document.getElementById('mixerTitle').textContent = curated
                    ? curated.label
                    : `${{base.shortName}} + ${{extra.shortName}} (${{base.num}}, ${{extra.num}})`;
                document.getElementById('mixerGoalText').textContent = `Прагне ${{base.goalText}}.`;
                document.getElementById('mixerToolText').textContent = `Використовує для цього ${{extra.toolText}}.`;
                document.getElementById('mixerSynergyText').textContent = curated
                    ? curated.note
                    : `У цій зв'язці ведучий ${{base.shortName.toLowerCase()}} задає головний напрямок життя й мотивації, а додатковий ${{extra.shortName.toLowerCase()}} дає робочі прийоми. Якщо поміняти їх місцями (${{extra.num}}, ${{base.num}}), зміниться сама мета поведінки — перевір кнопкою «⇄ Поміняти місцями».`;
            }}

            document.getElementById('mixerOpenBaseBtn').textContent = `Досьє: ${{base.shortName}} →`;
            document.getElementById('mixerOpenBaseBtn').onclick = () => openRadical(base.id);
            document.getElementById('mixerOpenExtraBtn').textContent = `Досьє: ${{extra.shortName}} →`;
            document.getElementById('mixerOpenExtraBtn').onclick = () => openRadical(extra.id);
            document.getElementById('mixerOpenExtraBtn').style.display = base.id === extra.id ? 'none' : 'inline-flex';
        }}

        function swapMixer() {{
            const a = document.getElementById('baseRadicalSelect');
            const b = document.getElementById('extraRadicalSelect');
            const tmp = a.value;
            a.value = b.value;
            b.value = tmp;
            updateMixer();
        }}

        function randomMixer() {{
            const a = document.getElementById('baseRadicalSelect');
            const b = document.getElementById('extraRadicalSelect');
            const i1 = Math.floor(Math.random() * RADICALS.length);
            let i2 = Math.floor(Math.random() * RADICALS.length);
            while (i2 === i1) i2 = Math.floor(Math.random() * RADICALS.length);
            a.value = RADICALS[i1].id;
            b.value = RADICALS[i2].id;
            updateMixer();
        }}

        // Set iconic book pair (1 + 4: Hysteroid + Emotive) on initial load
        document.getElementById('baseRadicalSelect').value = 'hysteroid';
        document.getElementById('extraRadicalSelect').value = 'emotive';
        updateMixer();

        /* ================= SCROLL TO TOP ================= */
        function scrollToTop() {{
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}

        window.addEventListener('scroll', () => {{
            const btn = document.getElementById('scrollTopBtn');
            btn.classList.toggle('visible', window.scrollY > 360);
        }});
    </script>
</body>
</html>
'''

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated {OUT_HTML} ({len(radicals)} radicals, {len(pair_notes)} curated pair notes)")


if __name__ == "__main__":
    build_psychotypes_page()

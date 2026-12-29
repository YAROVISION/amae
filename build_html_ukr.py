import glob
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTENT_JSON_PATH = os.path.join(BASE_DIR, "emotions_content_uk.json")
SEGMENTS_DIR = os.path.join(BASE_DIR, "segments")

# Complete classification of all 154 emotions from Tiffany Watt Smith's book
classification_data = {
    # 1. Екзистенційні - Абстрактні
    "ACEDIA": ("1. Екзистенційні - Абстрактні", "Негативні", "Ацедія"),
    "DESPAIR": ("1. Екзистенційні - Абстрактні", "Негативні", "Відчай"),
    "LONELINESS": ("1. Екзистенційні - Абстрактні", "Негативні", "Самотність"),
    "MELANCHOLY": ("1. Екзистенційні - Абстрактні", "Негативні", "Меланхолія"),
    "TOSKA": ("1. Екзистенційні - Абстрактні", "Негативні", "Тоска"),
    "VIRAHA": ("1. Екзистенційні - Абстрактні", "Негативні", "Віраха"),
    "AL": ("1. Екзистенційні - Абстрактні", "Негативні", "Жаль (Żal)"),
    "VULNERABILITY": ("1. Екзистенційні - Абстрактні", "Негативні", "Вразливість"),
    "MONO NO AWARE": ("1. Екзистенційні - Абстрактні", "Змішані", "Моно-но-аваре"),
    "SAUDADE": ("1. Екзистенційні - Абстрактні", "Змішані", "Саудаде"),
    "WONDER": ("1. Екзистенційні - Абстрактні", "Змішані", "Диво / Трепет"),
    "LOVE": ("1. Екзистенційні - Абстрактні", "Позитивні", "Любов"),
    "JOY": ("1. Екзистенційні - Абстрактні", "Позитивні", "Радість"),
    "ECSTASY": ("1. Екзистенційні - Абстрактні", "Позитивні", "Екстаз"),
    "EUPHORIA": ("1. Екзистенційні - Абстрактні", "Позитивні", "Ейфорія"),
    "COMPASSION": ("1. Екзистенційні - Абстрактні", "Позитивні", "Співчуття"),

    # 2. Базові - Загальні
    "ANGER": ("2. Базові - Загальні", "Негативні", "Гнів"),
    "RAGE": ("2. Базові - Загальні", "Негативні", "Лють"),
    "ANXIETY": ("2. Базові - Загальні", "Негативні", "Тривога"),
    "APATHY": ("2. Базові - Загальні", "Негативні", "Апатія"),
    "BOREDOM": ("2. Базові - Загальні", "Негативні", "Нудьга"),
    "CONTEMPT": ("2. Базові - Загальні", "Негативні", "Презирство"),
    "DISAPPOINTMENT": ("2. Базові - Загальні", "Негативні", "Розчарування"),
    "DISGUST": ("2. Базові - Загальні", "Негативні", "Огида"),
    "DISMAY": ("2. Базові - Загальні", "Негативні", "Збентеження"),
    "DREAD": ("2. Базові - Загальні", "Негативні", "Моторошний страх"),
    "ENVY": ("2. Базові - Загальні", "Негативні", "Заздрість"),
    "FEAR": ("2. Базові - Загальні", "Негативні", "Страх"),
    "FRUSTRATION": ("2. Базові - Загальні", "Негативні", "Фрустрація"),
    "GRIEF": ("2. Базові - Загальні", "Негативні", "Горе"),
    "GUILT": ("2. Базові - Загальні", "Негативні", "Провина"),
    "HATRED": ("2. Базові - Загальні", "Негативні", "Ненависть"),
    "IMPATIENCE": ("2. Базові - Загальні", "Негативні", "Нетерпіння"),
    "IRRITATION": ("2. Базові - Загальні", "Негативні", "Роздратування"),
    "JEALOUSY": ("2. Базові - Загальні", "Негативні", "Ревнощі"),
    "PANIC": ("2. Базові - Загальні", "Негативні", "Паніка"),
    "REGRET": ("2. Базові - Загальні", "Негативні", "Жаль за скоєним"),
    "REMORSE": ("2. Базові - Загальні", "Негативні", "Докори сумління"),
    "SADNESS": ("2. Базові - Загальні", "Негативні", "Смуток"),
    "SHAME": ("2. Базові - Загальні", "Негативні", "Сором"),
    "TERROR": ("2. Базові - Загальні", "Негативні", "Жах"),
    "WORRY": ("2. Базові - Загальні", "Негативні", "Занепокоєння"),
    "ANTICIPATION": ("2. Базові - Загальні", "Змішані", "Передчуття"),
    "CURIOSITY": ("2. Базові - Загальні", "Змішані", "Цікавість"),
    "EMPATHY": ("2. Базові - Загальні", "Змішані", "Емпатія"),
    "RELUCTANCE": ("2. Базові - Загальні", "Змішані", "Неохота"),
    "SHOCK": ("2. Базові - Загальні", "Змішані", "Шок"),
    "SURPRISE": ("2. Базові - Загальні", "Змішані", "Сюрприз"),
    "UNCERTAINTY": ("2. Базові - Загальні", "Змішані", "Невпевненість"),
    "CALM": ("2. Базові - Загальні", "Позитивні", "Спокій"),
    "CAREFREE": ("2. Базові - Загальні", "Позитивні", "Безтурботність"),
    "CHEERFULNESS": ("2. Базові - Загальні", "Позитивні", "Життєрадісність"),
    "COMFORT": ("2. Базові - Загальні", "Позитивні", "Комфорт"),
    "CONFIDENCE": ("2. Базові - Загальні", "Позитивні", "Впевненість"),
    "CONTENTMENT": ("2. Базові - Загальні", "Позитивні", "Задоволеність"),
    "COURAGE": ("2. Базові - Загальні", "Позитивні", "Сміливість"),
    "DELIGHT": ("2. Базові - Загальні", "Позитивні", "Втіха / Захоплення"),
    "DESIRE": ("2. Базові - Загальні", "Позитивні", "Бажання"),
    "EXCITEMENT": ("2. Базові - Загальні", "Позитивні", "Захоплення / Збудження"),
    "FEELING GOOD (About Yourself)": ("2. Базові - Загальні", "Позитивні", "Відчуття власної гідності"),
    "GLADSOMENESS": ("2. Базові - Загальні", "Позитивні", "Радісність"),
    "GLEE": ("2. Базові - Загальні", "Позитивні", "Бурхлива радість"),
    "GRATITUDE": ("2. Базові - Загальні", "Позитивні", "Вдячність"),
    "HAPPINESS": ("2. Базові - Загальні", "Позитивні", "Щастя"),
    "HOPEFULNESS": ("2. Базові - Загальні", "Позитивні", "Надія"),
    "PRIDE": ("2. Базові - Загальні", "Позитивні", "Гордість"),
    "RELIEF": ("2. Базові - Загальні", "Позитивні", "Полегшення"),
    "SATISFACTION": ("2. Базові - Загальні", "Позитивні", "Задоволення"),
    "TRIUMPH": ("2. Базові - Загальні", "Позитивні", "Тріумф"),

    # 3. Контекстуальні - Соціальні
    "ABHIMAN": ("3. Контекстуальні - Соціальні", "Негативні", "Абхіман"),
    "CHEESED (Off)": ("3. Контекстуальні - Соціальні", "Негативні", "Сита по горло"),
    "DISGRUNTLEMENT": ("3. Контекстуальні - Соціальні", "Негативні", "Невдоволення"),
    "EMBARRASSMENT": ("3. Контекстуальні - Соціальні", "Негативні", "Зніяковіння"),
    "EXASPERATION": ("3. Контекстуальні - Соціальні", "Негативні", "Озвіріле роздратування"),
    "FRAUD Feeling Like a": ("3. Контекстуальні - Соціальні", "Негативні", "Синдром самозванця"),
    "HAN": ("3. Контекстуальні - Соціальні", "Негативні", "Хан"),
    "HOMESICKNESS": ("3. Контекстуальні - Соціальні", "Негативні", "Туга за домом"),
    "HUFF In a": ("3. Контекстуальні - Соціальні", "Негативні", "Надута образа"),
    "HUMILIATION": ("3. Контекстуальні - Соціальні", "Негативні", "Приниження"),
    "INDIGNATION": ("3. Контекстуальні - Соціальні", "Негативні", "Обурення"),
    "INSULTED Feeling": ("3. Контекстуальні - Соціальні", "Негативні", "Відчуття образи"),
    "LITOST": ("3. Контекстуальні - Соціальні", "Негативні", "Літость"),
    "MALU": ("3. Контекстуальні - Соціальні", "Негативні", "Малу"),
    "OIME": ("3. Контекстуальні - Соціальні", "Негативні", "Оіме"),
    "OVERWHELMED Feeling": ("3. Контекстуальні - Соціальні", "Негативні", "Перевантаження"),
    "PARANOIA": ("3. Контекстуальні - Соціальні", "Негативні", "Параноя"),
    "REPROACHFULNESS": ("3. Контекстуальні - Соціальні", "Негативні", "Докірливість"),
    "RESENTMENT": ("3. Контекстуальні - Соціальні", "Негативні", "Гірка образа"),
    "SELF-PITY": ("3. Контекстуальні - Соціальні", "Негативні", "Жалість до себе"),
    "SONG": ("3. Контекстуальні - Соціальні", "Негативні", "Сонг"),
    "SUSPICION": ("3. Контекстуальні - Соціальні", "Негативні", "Підозра"),
    "VENGEFULNESS": ("3. Контекстуальні - Соціальні", "Негативні", "Мстивість"),
    "VERGENZA AJENA": ("3. Контекстуальні - Соціальні", "Негативні", "Іспанський сором"),
    "AMAE": ("3. Контекстуальні - Соціальні", "Змішані", "Амае"),
    "BAFFLEMENT": ("3. Контекстуальні - Соціальні", "Змішані", "Спантеличення"),
    "BEFUDDLEMENT": ("3. Контекстуальні - Соціальні", "Змішані", "Плутанина думок"),
    "BEWILDERMENT": ("3. Контекстуальні - Соціальні", "Змішані", "Здивування"),
    "BROODINESS": ("3. Контекстуальні - Соціальні", "Змішані", "Батьківська туга"),
    "DPAYSEMENT": ("3. Контекстуальні - Соціальні", "Змішані", "Депайземан"),
    "FAGO": ("3. Контекстуальні - Соціальні", "Змішані", "Фаго"),
    "GRENG JAI": ("3. Контекстуальні - Соціальні", "Змішані", "Гренг Джай"),
    "HIRAETH": ("3. Контекстуальні - Соціальні", "Змішані", "Хірает"),
    "INHABITIVENESS": ("3. Контекстуальні - Соціальні", "Змішані", "Прихильність до місця"),
    "LIGET": ("3. Контекстуальні - Соціальні", "Змішані", "Лігет"),
    "MAN": ("3. Контекстуальні - Соціальні", "Змішані", "Ман"),
    "PERVERSITY": ("3. Контекстуальні - Соціальні", "Змішані", "Дух суперечності"),
    "PHILOPROGENITIVENESS": ("3. Контекстуальні - Соціальні", "Змішані", "Філопрогенітивність"),
    "PITY": ("3. Контекстуальні - Соціальні", "Змішані", "Жалість"),
    "RIVALRY": ("3. Контекстуальні - Соціальні", "Змішані", "Суперництво"),
    "SCHADENFREUDE": ("3. Контекстуальні - Соціальні", "Змішані", "Шаденфройде"),
    "SMUGNESS": ("3. Контекстуальні - Соціальні", "Змішані", "Самозадоволення"),
    "WANDERLUST": ("3. Контекстуальні - Соціальні", "Змішані", "Вандерлюст"),
    "COMPERSION": ("3. Контекстуальні - Соціальні", "Позитивні", "Комперсія"),
    "GEZELLIGHEID": ("3. Контекстуальні - Соціальні", "Позитивні", "Гезеллігхейд"),
    "HOMEFULNESS": ("3. Контекстуальні - Соціальні", "Позитивні", "Відчуття дому"),
    "HUMBLE Feeling": ("3. Контекстуальні - Соціальні", "Позитивні", "Смиренність"),
    "HWYL": ("3. Контекстуальні - Соціальні", "Позитивні", "Хвіл"),
    "IJIRASHII": ("3. Контекстуальні - Соціальні", "Позитивні", "Ідзірасії"),
    "MUDITA": ("3. Контекстуальні - Соціальні", "Позитивні", "Мудіта"),
    "NAKHES": ("3. Контекстуальні - Соціальні", "Позитивні", "Нахес"),
    "PRONOIA": ("3. Контекстуальні - Соціальні", "Позитивні", "Проноя"),
    "WARM GLOW": ("3. Контекстуальні - Соціальні", "Позитивні", "Тепле сяйво"),

    # 4. Високоспецифічні - Фізичні
    "AMBIGUPHOBIA": ("4. Високоспецифічні - Фізичні", "Негативні", "Амбігуфобія"),
    "AWUMBUK": ("4. Високоспецифічні - Фізичні", "Негативні", "Авумбук"),
    "CLAUSTROPHOBIA": ("4. Високоспецифічні - Фізичні", "Негативні", "Клаустрофобія"),
    "COLLYWOBBLES The": ("4. Високоспецифічні - Фізичні", "Негативні", "Колівоблз"),
    "CYBERCHONDRIA": ("4. Високоспецифічні - Фізичні", "Негативні", "Кіберхондрія"),
    "DISAPPEAR The Desire to": ("4. Високоспецифічні - Фізичні", "Негативні", "Бажання зникнути"),
    "HEEBIE-JEEBIES The": ("4. Високоспецифічні - Фізичні", "Негативні", "Хібі-джібіз"),
    "MATUTOLYPEA": ("4. Високоспецифічні - Фізичні", "Негативні", "Матутоліпея"),
    "MIFFED A Bit": ("4. Високоспецифічні - Фізичні", "Негативні", "Легка образа"),
    "NGINYIWARRARRINGU": ("4. Високоспецифічні - Фізичні", "Негативні", "Нгіньїварраррінгу"),
    "PEUR DES ESPACES": ("4. Високоспецифічні - Фізичні", "Негативні", "Агорафобія"),
    "PI YE A Fit of Q": ("4. Високоспецифічні - Фізичні", "Негативні", "Спалах образи"),
    "POSTAL Going": ("4. Високоспецифічні - Фізичні", "Негативні", "Зірватись із котушок"),
    "RINGXIETY": ("4. Високоспецифічні - Фізичні", "Негативні", "Рингзаєті"),
    "ROAD RAGE": ("4. Високоспецифічні - Фізичні", "Негативні", "Дорожній гнів"),
    "TECHNOSTRESS": ("4. Високоспецифічні - Фізичні", "Негативні", "Технострес"),
    "TORSCHLUSSPANIK": ("4. Високоспецифічні - Фізичні", "Негативні", "Торшлюсспанік"),
    "UMPTY": ("4. Високоспецифічні - Фізичні", "Негативні", "Ампті"),
    "BRABANT": ("4. Високоспецифічні - Фізичні", "Змішані", "Брабант"),
    "FORMAL FEELING A": ("4. Високоспецифічні - Фізичні", "Змішані", "Формальне заціпеніння"),
    "Hoard The Urge to": ("4. Високоспецифічні - Фізичні", "Змішані", "Потяг до накопичення"),
    "HUNGER": ("4. Високоспецифічні - Фізичні", "Змішані", "Голод"),
    "IKTSUARPOK": ("4. Високоспецифічні - Фізичні", "Змішані", "Іктсуарпок"),
    "ILINX": ("4. Високоспецифічні - Фізичні", "Змішані", "Ілінкс"),
    "KAUKOKAIPUU": ("4. Високоспецифічні - Фізичні", "Змішані", "Каукокайпуу"),
    "LAPPEL DU VIDE": ("4. Високоспецифічні - Фізичні", "Змішані", "Поклик порожнечі"),
    "MEHAMEHA": ("4. Високоспецифічні - Фізичні", "Змішані", "Мехамеха"),
    "MORBID CURIOSITY": ("4. Високоспецифічні - Фізичні", "Змішані", "Хвороблива цікавість"),
    "NOSTALGIA": ("4. Високоспецифічні - Фізичні", "Змішані", "Ностальгія"),
    "RUINENLUST": ("4. Високоспецифічні - Фізичні", "Змішані", "Руїненлюст"),
    "BASOREXIA": ("4. Високоспецифічні - Фізичні", "Позитивні", "Базорексія"),
    "DOLCE FAR NIENTE": ("4. Високоспецифічні - Фізичні", "Позитивні", "Солодке нічогонероблення"),
}

DISPLAY_ORIGINAL_FIXES = {
    "AL": "Żal",
    "DPAYSEMENT": "Dépaysement",
    "VERGENZA AJENA": "Vergüenza ajena",
    "PI YE A Fit of Q": "Pique",
    "LAPPEL DU VIDE": "L’appel du vide",
    "COLLYWOBBLES The": "The Collywobbles",
    "DISAPPEAR The Desire to": "The Desire to Disappear",
    "HEEBIE-JEEBIES The": "The Heebie-Jeebies",
    "FRAUD Feeling Like a": "Feeling Like a Fraud",
    "HUFF In a": "In a Huff",
    "INSULTED Feeling": "Feeling Insulted",
    "OVERWHELMED Feeling": "Feeling Overwhelmed",
    "HUMBLE Feeling": "Feeling Humble",
    "MIFFED A Bit": "A Bit Miffed",
    "POSTAL Going": "Going Postal",
    "FORMAL FEELING A": "A Formal Feeling",
    "Hoard The Urge to": "The Urge to Hoard",
}

LEVELS = [
    ("1. Екзистенційні - Абстрактні", "Екзистенційні — Абстрактні", "cat-1", "Глибокі світоглядні стани про час, сенс, розлуку та вічність"),
    ("2. Базові - Загальні", "Базові — Загальні", "cat-2", "Фундаментальні людські емоції, знайомі в кожному житті"),
    ("3. Контекстуальні - Соціальні", "Контекстуальні — Соціальні", "cat-3", "Почуття, що народжуються між людьми, у культурі та суспільстві"),
    ("4. Високоспецифічні - Фізичні", "Високоспецифічні — Фізичні", "cat-4", "Тонкі тригери, тілесні реакції та дивні емоції сучасного світу"),
]

VALENCES = [
    ("Позитивні", "positive", "pos"),
    ("Змішані", "mixed", "mix"),
    ("Негативні", "negative", "neg"),
]


def extract_all_see_also():
    aliases = {}
    for key in classification_data:
        disp = DISPLAY_ORIGINAL_FIXES.get(key, key)
        variants = {
            key.upper(),
            disp.upper(),
            re.sub(r"[^A-ZÀ-Ž ]+", "", key.upper()).strip(),
            re.sub(r"[^A-ZÀ-Ž ]+", "", disp.upper()).strip(),
        }
        extra = {
            "PI YE A Fit of Q": {"PIQUE", "PIQUE, A FIT OF", "PIQUE A FIT OF"},
            "AL": {"ZAL", "ŻAL"},
            "DPAYSEMENT": {"DEPAYSEMENT", "DÉPAYSEMENT"},
            "VERGENZA AJENA": {"VERGUENZA AJENA", "VERGÜENZA AJENA"},
            "LAPPEL DU VIDE": {"L'APPEL DU VIDE", "APPEL DU VIDE"},
            "HUFF In a": {"HUFF", "HUFF, IN A"},
            "MIFFED A Bit": {"MIFFED", "MIFFED, A BIT"},
            "POSTAL Going": {"POSTAL", "POSTAL, GOING"},
            "COLLYWOBBLES The": {"COLLYWOBBLES", "COLLYWOBBLES, THE"},
            "HEEBIE-JEEBIES The": {"HEEBIE-JEEBIES", "HEEBIE JEEBIES"},
            "FRAUD Feeling Like a": {"FRAUD", "FRAUD, FEELING LIKE A"},
            "INSULTED Feeling": {"INSULTED", "INSULTED, FEELING"},
            "OVERWHELMED Feeling": {"OVERWHELMED", "OVERWHELMED, FEELING"},
            "HUMBLE Feeling": {"HUMBLE", "HUMBLE, FEELING"},
            "DISAPPEAR The Desire to": {"DISAPPEAR", "DESIRE TO DISAPPEAR"},
            "Hoard The Urge to": {"HOARD", "URGE TO HOARD"},
            "FORMAL FEELING A": {"FORMAL FEELING", "FORMAL FEELING, A"},
            "FEELING GOOD (About Yourself)": {"FEELING GOOD", "FEELING GOOD ABOUT YOURSELF"},
            "CHEESED (Off)": {"CHEESED", "CHEESED OFF"},
        }
        variants.update(extra.get(key, set()))
        for v in variants:
            if len(v) >= 3:
                aliases[v] = key

    sorted_aliases = sorted(aliases.items(), key=lambda x: -len(x[0]))
    result = {}

    for path in sorted(glob.glob(os.path.join(SEGMENTS_DIR, "*.md"))):
        base = os.path.splitext(os.path.basename(path))[0]
        if base not in classification_data:
            continue
        raw = open(path, encoding="utf-8").read().split("\n---")[0]
        lines = raw.splitlines()
        if lines and lines[0].startswith("##"):
            lines = lines[1:]
        text = "\n".join(lines)

        upper_tokens = re.findall(r"\b[A-ZÀ-Ž][A-ZÀ-Ž\-' ]{2,}\b", text)
        see_blocks = re.findall(r"(?:_?See(?: also)?_?\s*:?\s*)([^\n\.]+)", text, flags=re.IGNORECASE)
        see_upper = " ; ".join(see_blocks).upper()
        candidates_upper = see_upper + " ; " + " ; ".join(upper_tokens).upper()

        found = []
        for alias, target_key in sorted_aliases:
            if target_key == base or target_key in found:
                continue
            if re.search(r"(?<![A-ZÀ-Ž])" + re.escape(alias) + r"(?![A-ZÀ-Ž])", candidates_upper):
                if alias in {"MAN", "SONG", "HAN"} and alias not in see_upper:
                    continue
                found.append(target_key)
        result[base] = found
    return result


def escape_html(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def slugify_key(key: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", key.lower().strip()).strip("-")


def build_site():
    with open(CONTENT_JSON_PATH, encoding="utf-8") as f:
        uk_content = json.load(f)

    see_also_map = extract_all_see_also()

    # Load audio manifest if generated
    audio_manifest = {}
    audio_manifest_path = os.path.join(BASE_DIR, "audio", "manifest.json")
    if os.path.exists(audio_manifest_path):
        with open(audio_manifest_path, encoding="utf-8") as f:
            audio_manifest = json.load(f)

    images_dir = os.path.join(BASE_DIR, "images", "emotions")

    # Build unified dataset for JS
    emotions_list = []
    val_lookup = {v[0]: (v[1], v[2]) for v in VALENCES}
    level_lookup = {lv[0]: (i + 1, lv[1], lv[2]) for i, lv in enumerate(LEVELS)}

    for idx, (key, (level_raw, val_name, ukr_title)) in enumerate(sorted(classification_data.items(), key=lambda x: x[1][2]), start=1):
        rich = uk_content[key]
        val_class, val_code = val_lookup[val_name]
        lvl_num, lvl_title, lvl_class = level_lookup[level_raw]
        slug = slugify_key(key)

        img_rel = None
        if os.path.exists(os.path.join(images_dir, f"{slug}.webp")):
            img_rel = f"images/emotions/{slug}.webp"
        elif os.path.exists(os.path.join(images_dir, f"{slug}.jpg")):
            img_rel = f"images/emotions/{slug}.jpg"

        aud_info = audio_manifest.get(key)
        aud_rel = aud_info["file"] if aud_info and os.path.exists(os.path.join(BASE_DIR, aud_info["file"])) else None
        aud_dur = aud_info["duration"] if aud_rel else None

        emotions_list.append({
            "id": key,
            "slug": slug,
            "num": idx,
            "title": ukr_title,
            "orig": DISPLAY_ORIGINAL_FIXES.get(key, key.title()),
            "level": lvl_num,
            "levelTitle": lvl_title,
            "levelClass": lvl_class,
            "valence": val_code,
            "valenceLabel": val_name,
            "valenceClass": val_class,
            "origin": rich["origin"],
            "isCultural": bool(rich["is_cultural"]),
            "summary": rich["summary"],
            "history": rich["history"],
            "manifestation": rich["manifestation"],
            "compass": rich["compass"],
            "quizType": rich["quiz_type"],
            "quizPrompt": rich["quiz_prompt"],
            "quizHint": rich["quiz_hint"],
            "seeAlso": [k for k in see_also_map.get(key, []) if k in classification_data],
            "image": img_rel,
            "audio": aud_rel,
            "audioDuration": aud_dur,
        })

    # Write emotions-data.js (works on GitHub Pages AND file://)
    data_js_path = os.path.join(BASE_DIR, "emotions-data.js")
    with open(data_js_path, "w", encoding="utf-8") as f:
        f.write("window.EMOTIONS_DATA = ")
        json.dump(emotions_list, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    img_count = sum(1 for e in emotions_list if e["image"])
    aud_count = sum(1 for e in emotions_list if e["audio"])
    print(f"Generated {data_js_path} ({len(emotions_list)} emotions | {img_count} portraits | {aud_count} audio guides)")

    by_key = {e["id"]: e for e in emotions_list}
    cultural_count = sum(1 for e in emotions_list if e["isCultural"])

    # Auto-build virtualized carousel from ALL emotions that have a 3D portrait (AMAE first!)
    featured_order = ["AMAE", "WONDER", "EUPHORIA", "MELANCHOLY", "RAGE", "CURIOSITY"]
    with_img_ids = [k for k in featured_order if k in by_key and by_key[k]["image"]]
    for e in emotions_list:
        if e["image"] and e["id"] not in with_img_ids:
            with_img_ids.append(e["id"])

    carousel_slides_data = []
    for c_id in with_img_ids:
        ce = by_key[c_id]
        c_summary = ce["summary"]
        if len(c_summary) > 125:
            c_summary = c_summary[:122].rsplit(" ", 1)[0] + "…"
        carousel_slides_data.append({
            "id": c_id,
            "img": ce["image"],
            "title": ce["title"],
            "origin": ce["origin"],
            "valence": ce["valence"],
            "summary": c_summary,
        })
    carousel_slides_json = json.dumps(carousel_slides_data, ensure_ascii=False)
    first_slide = carousel_slides_data[0]
    total_slides_str = f"{len(carousel_slides_data):02d}"

    # Pre-render encyclopedia sections for fast initial paint & SEO
    sections_html = ""
    for lvl_idx, (level_raw, level_display, cat_class, level_desc) in enumerate(LEVELS, start=1):
        cat_items = [e for e in emotions_list if e["level"] == lvl_idx]
        sections_html += f'''
        <section id="{cat_class}" class="category-section {cat_class}">
            <div class="category-header-row">
                <div>
                    <span class="category-index">РІВЕНЬ 0{lvl_idx}</span>
                    <h2 class="category-title">{escape_html(level_display)}</h2>
                    <p class="category-subtitle">{escape_html(level_desc)}</p>
                </div>
                <span class="category-count">{len(cat_items)}</span>
            </div>
'''
        for val_name, val_class, val_code in VALENCES:
            group_items = [e for e in cat_items if e["valence"] == val_code]
            if not group_items:
                continue
            sections_html += f'''
            <div class="valence-group" data-valence="{val_code}">
                <div class="valence-header {val_class}">
                    <span class="chip"></span><span>{escape_html(val_name)} ({len(group_items)})</span>
                </div>
                <div class="cards-grid">
'''
            for e in sorted(group_items, key=lambda x: x["title"]):
                safe_id = e["id"].replace("\\", "\\\\").replace("'", "\\'")
                cult_attr = "1" if e["isCultural"] else "0"
                teaser = e["summary"]
                if len(teaser) > 105:
                    teaser = teaser[:102].rsplit(" ", 1)[0] + "…"
                thumb_html = (
                    f'<img class="card-thumb" src="{e["image"]}" alt="" loading="lazy">'
                    if e["image"]
                    else ""
                )
                audio_icon = '<span class="card-audio-dot" title="Є аудіогід" aria-hidden="true">♪</span>' if e["audio"] else ""
                sections_html += f'''
                    <button type="button" class="emotion-card {val_code}" data-id="{escape_html(e['id'])}" data-valence="{val_code}" data-cultural="{cult_attr}" onclick="openEmotionById('{safe_id}')">
                        <div class="card-top">
                            <div class="card-head-left">
                                {thumb_html}
                                <span class="quest-title">{escape_html(e['title'])}</span>
                            </div>
                            <span class="card-badges-right">{audio_icon}<span class="card-badge-done" title="Досліджено" aria-hidden="true">✓</span></span>
                        </div>
                        <p class="card-teaser">{escape_html(teaser)}</p>
                        <div class="quest-desc">
                            <span class="quest-origin">{escape_html(e['origin'])}</span>
                        </div>
                    </button>
'''
            sections_html += '''
                </div>
            </div>
'''
        sections_html += '''
        </section>
'''

    html = f'''<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Амае — Енциклопедія людських емоцій та гра</title>

    <!-- Open Graph Meta Tags -->
    <meta property="og:title" content="Амае — 154 відтінки людських почуттів і гра">
    <meta property="og:description" content="Україномовна інтерактивна енциклопедія 154 людських емоцій та гра «Ловець емоційної погоди» за книгою Тіффані Вотт Сміт.">
    <meta property="og:image" content="https://amae.topolevsky.cloud/og-image.jpg">
    <meta property="og:url" content="https://amae.topolevsky.cloud/">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="https://amae.topolevsky.cloud/og-image.jpg">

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

        h1, h2, h3, .brand-name, .quest-title, .stamp, .ticket-rank {{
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
            gap: 0.3rem;
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.22rem;
        }}

        .nav-tab {{
            font-family: var(--font-body);
            font-size: 0.88rem;
            font-weight: 800;
            color: var(--ink);
            background: transparent;
            border: 2px solid transparent;
            border-radius: 999px;
            padding: 0.42rem 1rem;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            transition: background 0.15s, color 0.15s, transform 0.12s;
            white-space: nowrap;
        }}

        .nav-tab:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .nav-tab.active {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .nav-pill-tag {{
            font-family: var(--font-mono);
            font-size: 0.68rem;
            background: var(--olive);
            color: var(--olive-fg);
            border: 1.5px solid var(--ink);
            border-radius: 999px;
            padding: 0.05rem 0.4rem;
            line-height: 1.25;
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

        .progress-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            background: var(--stone);
            border: 2px solid var(--ink);
            border-radius: 999px;
            padding: 0.35rem 0.75rem;
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            cursor: pointer;
            color: var(--stone-fg);
            transition: background 0.15s;
            white-space: nowrap;
        }}

        .progress-pill:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .progress-mini-bar {{
            width: 2.2rem;
            height: 0.45rem;
            background: var(--surface);
            border: 1.5px solid var(--border);
            border-radius: 999px;
            overflow: hidden;
        }}

        .progress-mini-fill {{
            height: 100%;
            width: 0%;
            background: var(--teal);
            transition: width 0.3s ease;
        }}

        .header-random-btn {{
            font-family: var(--font-body);
            font-size: 0.84rem;
            font-weight: 800;
            background: var(--olive);
            color: var(--olive-fg);
            border: 2px solid var(--ink);
            border-radius: 999px;
            padding: 0.42rem 0.9rem;
            cursor: pointer;
            white-space: nowrap;
            transition: transform 0.12s, background 0.15s, color 0.15s;
        }}

        .header-random-btn:hover {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
            transform: translateY(-1px);
        }}

        .header-random-btn:active {{
            transform: translateY(2px);
        }}

        /* ================= VIEWS ================= */
        .view-panel {{
            display: none;
            flex-direction: column;
            gap: 1.4rem;
        }}

        .view-panel.active {{
            display: flex;
        }}

        /* ================= HERO ================= */
        .hero {{
            padding: 1.25rem 0 0.75rem;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            gap: 1.35rem;
        }}

        .hero-top-grid {{
            width: 100%;
            display: grid;
            grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
            gap: clamp(1.5rem, 4vw, 3rem);
            align-items: center;
        }}

        .hero-copy {{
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
            font-size: clamp(2.5rem, 6.5vw, 4.9rem);
            font-weight: 800;
            line-height: 0.98;
            color: var(--ink);
            max-width: 14ch;
        }}

        .hero-desc {{
            font-size: 1.04rem;
            color: var(--muted);
            max-width: 38rem;
            line-height: 1.6;
        }}

        .hero-cta-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            margin-top: 0.2rem;
        }}

        /* ================= HERO 3D FACE CAROUSEL ================= */
        .hero-carousel {{
            width: 100%;
            max-width: 26rem;
            justify-self: end;
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 1.75rem;
            box-shadow: 0 7px 0 var(--shadow);
            overflow: hidden;
            display: flex;
            flex-direction: column;
        }}

        .carousel-stage {{
            position: relative;
            width: 100%;
            aspect-ratio: 1 / 1;
            overflow: hidden;
            background: var(--stone-soft);
            cursor: pointer;
            user-select: none;
        }}

        .carousel-slide {{
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            opacity: 0;
            transform: scale(1.045);
            transition: opacity 0.55s ease, transform 0.6s ease;
            pointer-events: none;
        }}

        .carousel-slide.active {{
            opacity: 1;
            transform: scale(1);
        }}

        .carousel-overlay-top {{
            position: absolute;
            top: 0.85rem;
            left: 0.85rem;
            right: 0.85rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            z-index: 3;
            pointer-events: none;
        }}

        .carousel-counter {{
            font-family: var(--font-mono);
            font-size: 0.75rem;
            font-weight: 700;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.22rem 0.68rem;
            box-shadow: 0 3px 0 var(--shadow);
        }}

        .carousel-arrows {{
            display: inline-flex;
            gap: 0.4rem;
            pointer-events: auto;
        }}

        .carousel-arrow {{
            width: 2.15rem;
            height: 2.15rem;
            border-radius: 50%;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            box-shadow: 0 3px 0 var(--shadow);
            cursor: pointer;
            font-size: 1rem;
            font-weight: 800;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            transition: background 0.14s, transform 0.12s;
        }}

        .carousel-arrow:hover {{
            background: var(--olive);
            color: var(--olive-fg);
            transform: translateY(-1px);
        }}

        .carousel-arrow:active {{
            transform: translateY(2px);
        }}

        .carousel-footer {{
            padding: 0.95rem 1.15rem 1rem;
            border-top: 2px solid var(--border);
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            background: var(--surface);
        }}

        .carousel-title-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
        }}

        .carousel-title {{
            font-family: var(--font-display);
            font-size: 1.12rem;
            font-weight: 800;
            color: var(--ink);
            line-height: 1.15;
        }}

        .carousel-open-btn {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            background: var(--teal);
            color: var(--teal-fg);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.22rem 0.7rem;
            cursor: pointer;
            white-space: nowrap;
            transition: background 0.15s, color 0.15s;
        }}

        .carousel-open-btn:hover {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
        }}

        .carousel-caption {{
            font-size: 0.85rem;
            line-height: 1.45;
            color: var(--muted);
            min-height: 2.5rem;
        }}

        .carousel-bottom-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            margin-top: 0.15rem;
        }}

        .carousel-origin {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--muted);
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .carousel-shuffle-btn {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            background: var(--surface-alt);
            color: var(--ink);
            border: 1.5px solid var(--border);
            border-radius: 999px;
            padding: 0.18rem 0.62rem;
            cursor: pointer;
            white-space: nowrap;
            transition: background 0.14s, color 0.14s;
        }}

        .carousel-shuffle-btn:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .carousel-progress-track {{
            width: 100%;
            height: 4px;
            background: var(--surface-alt);
            overflow: hidden;
        }}

        .carousel-progress-bar {{
            height: 100%;
            width: 0%;
            background: var(--teal);
            transition: width 0.28s ease;
        }}

        /* Catalog Card Thumbnails & Audio Cue */
        .card-head-left {{
            display: flex;
            align-items: center;
            gap: 0.65rem;
            min-width: 0;
        }}

        .card-thumb {{
            width: 2.85rem;
            height: 2.85rem;
            border-radius: 0.7rem;
            object-fit: cover;
            border: 1.5px solid var(--border);
            flex-shrink: 0;
            background: var(--stone-soft);
        }}

        .card-badges-right {{
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            flex-shrink: 0;
        }}

        .card-audio-dot {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--muted);
            opacity: 0.7;
        }}

        /* Game Portrait Preview */
        .game-portrait-row {{
            display: flex;
            align-items: center;
            gap: 1rem;
        }}

        .game-portrait-img {{
            display: none;
            width: 5rem;
            height: 5rem;
            border-radius: 1rem;
            object-fit: cover;
            border: 2px solid var(--border);
            box-shadow: 0 3px 0 var(--shadow);
            flex-shrink: 0;
        }}

        .game-portrait-img.visible {{
            display: block;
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
            background: rgba(16, 16, 16, 0.56);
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
            opacity: 0.9;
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

        .tactile-btn {{
            font-family: var(--font-body);
            font-size: 0.95rem;
            font-weight: 800;
            color: var(--teal-fg);
            background: var(--teal);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.72rem 1.35rem;
            box-shadow: 0 5px 0 var(--shadow);
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            transition: transform 0.14s, box-shadow 0.14s, background 0.14s, color 0.14s;
            text-decoration: none;
        }}

        .tactile-btn:hover {{
            background: var(--moss);
            color: var(--moss-fg);
            transform: translateY(-2px);
            box-shadow: 0 7px 0 var(--shadow);
        }}

        .tactile-btn:active {{
            transform: translateY(3px);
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

        .tactile-btn.yellow {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .tactile-btn.yellow:hover {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
        }}

        .tactile-btn.dark {{
            background: var(--ink);
            color: var(--surface);
        }}

        .tactile-btn.dark:hover {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        /* ================= CONTROLS & BASE-SELECT ================= */
        .controls-bar {{
            width: 100%;
            display: grid;
            grid-template-columns: 1.4fr 1fr 1fr;
            gap: 0.85rem;
            margin-top: 0.5rem;
            align-items: stretch;
        }}

        .search-input {{
            width: 100%;
            min-height: 3.35rem;
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.6rem 1.35rem;
            color: var(--ink);
            font: 600 0.96rem/1.4 var(--font-body);
            box-shadow: 0 5px 0 var(--shadow);
            transition: background 0.15s;
        }}

        .search-input::placeholder {{
            color: var(--muted);
            font-weight: 400;
        }}

        .search-input:focus {{
            background: var(--surface);
        }}

        .styled-select {{
            font: 700 0.94rem/1.3 var(--font-body);
            color: var(--ink);
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 999px;
            width: 100%;
            min-height: 3.35rem;
            padding: 0.55rem 1.2rem;
            box-shadow: 0 5px 0 var(--shadow);
            cursor: pointer;
        }}

        .chip {{
            display: inline-block;
            width: 0.95rem;
            height: 0.95rem;
            background: var(--c, var(--ink));
            border: 1.5px solid var(--ink);
            border-radius: 3px;
            vertical-align: middle;
            margin-right: 0.5rem;
            flex-shrink: 0;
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
                min-height: 2.75rem;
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

        .results-meta {{
            width: 100%;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
            font-family: var(--font-mono);
            font-size: 0.8rem;
            color: var(--muted);
            margin-top: 0.25rem;
        }}

        .clear-filters-btn {{
            all: unset;
            cursor: pointer;
            color: var(--terracotta);
            font-weight: 700;
            text-decoration: underline;
            display: none;
        }}

        .clear-filters-btn.visible {{
            display: inline;
        }}

        /* ================= CATEGORY SECTIONS ================= */
        .category-section {{
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 3.8vw, 2.75rem);
            background: var(--bg);
            color: var(--fg);
            display: flex;
            flex-direction: column;
            gap: 1.75rem;
            scroll-margin-top: 5.5rem;
            transition: background-color 0.28s ease, color 0.28s ease;
        }}

        .category-section.cat-1 {{ --bg: var(--teal); --fg: var(--teal-fg); }}
        .category-section.cat-2 {{ --bg: var(--olive); --fg: var(--olive-fg); }}
        .category-section.cat-3 {{ --bg: var(--terracotta); --fg: var(--terracotta-fg); }}
        .category-section.cat-4 {{ --bg: var(--stone); --fg: var(--stone-fg); }}

        .category-header-row {{
            display: flex;
            flex-wrap: wrap;
            align-items: flex-start;
            justify-content: space-between;
            gap: 1rem;
            border-bottom: 2px solid currentColor;
            padding-bottom: 1.1rem;
        }}

        .category-index {{
            display: inline-block;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            opacity: 0.82;
            margin-bottom: 0.3rem;
        }}

        .category-title {{
            font-size: clamp(1.45rem, 3.3vw, 2.25rem);
            font-weight: 800;
            line-height: 1.08;
            color: inherit;
        }}

        .category-subtitle {{
            margin-top: 0.45rem;
            font-size: 0.95rem;
            opacity: 0.88;
            max-width: 44rem;
        }}

        .category-count {{
            font-family: var(--font-mono);
            font-size: 0.88rem;
            font-weight: 700;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.25rem 0.85rem;
            box-shadow: 0 3px 0 var(--shadow);
        }}

        .valence-group {{
            display: flex;
            flex-direction: column;
            gap: 0.95rem;
        }}

        .valence-header {{
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            display: inline-flex;
            align-items: center;
            align-self: flex-start;
            gap: 0.45rem;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.26rem 0.85rem;
        }}

        .valence-header .chip {{
            margin-right: 0;
            width: 0.8rem;
            height: 0.8rem;
        }}

        .valence-header.positive .chip {{ --c: var(--teal); }}
        .valence-header.mixed .chip {{ --c: var(--olive); }}
        .valence-header.negative .chip {{ --c: var(--terracotta); }}

        .cards-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(min(100%, 16.5rem), 1fr));
            gap: 0.9rem;
        }}

        .emotion-card {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1rem;
            padding: 1.05rem 1.15rem;
            box-shadow: 0 4px 0 var(--shadow);
            transition: transform 0.14s ease, box-shadow 0.14s ease, background 0.14s ease;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 0.55rem;
            cursor: pointer;
            text-align: left;
            position: relative;
        }}

        .emotion-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 0 var(--shadow);
            background: var(--olive-soft);
        }}

        .emotion-card:active {{
            transform: translateY(2px);
            box-shadow: 0 2px 0 var(--shadow);
        }}

        .card-top {{
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 0.5rem;
        }}

        .quest-title {{
            font-size: 1.02rem;
            font-weight: 700;
            line-height: 1.22;
            color: var(--ink);
        }}

        .card-badge-done {{
            display: none;
            width: 1.4rem;
            height: 1.4rem;
            border-radius: 50%;
            background: var(--teal);
            color: var(--teal-fg);
            border: 1.5px solid var(--ink);
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 700;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}

        .emotion-card.discovered .card-badge-done {{
            display: inline-flex;
        }}

        .card-teaser {{
            font-size: 0.86rem;
            line-height: 1.45;
            color: var(--muted);
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}

        .emotion-card:hover .card-teaser {{
            color: var(--ink);
        }}

        .quest-desc {{
            font-family: var(--font-mono);
            font-size: 0.72rem;
            color: var(--muted);
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.42rem;
            margin-top: 0.15rem;
        }}

        .quest-desc::before {{
            content: "";
            width: 0.55rem;
            height: 0.55rem;
            border-radius: 2px;
            border: 1.5px solid var(--ink);
            flex-shrink: 0;
        }}

        .emotion-card.pos .quest-desc::before {{ background: var(--teal); }}
        .emotion-card.mix .quest-desc::before {{ background: var(--olive); }}
        .emotion-card.neg .quest-desc::before {{ background: var(--terracotta); }}

        .quest-origin {{
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .empty-state {{
            display: none;
            background: var(--stone);
            color: var(--ink);
            border: 2px dashed var(--ink);
            border-radius: 1.75rem;
            padding: 3rem 1.5rem;
            text-align: center;
            font-size: 1.1rem;
            font-weight: 700;
        }}

        /* ================= GAME VIEW ================= */
        .game-top-switch {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding-top: 0.75rem;
        }}

        .game-mode-tabs {{
            display: inline-flex;
            flex-wrap: wrap;
            gap: 0.65rem;
        }}

        .mode-pill {{
            font-family: var(--font-body);
            font-size: 0.95rem;
            font-weight: 800;
            color: var(--ink);
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.6rem 1.25rem;
            box-shadow: 0 4px 0 var(--shadow);
            cursor: pointer;
            transition: transform 0.12s, background 0.15s;
        }}

        .mode-pill:hover {{
            background: var(--olive-soft);
        }}

        .mode-pill.active {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .game-subpanel {{
            display: none;
        }}

        .game-subpanel.active {{
            display: block;
        }}

        /* Mode 1: Detective Quiz */
        .detective-board {{
            background: var(--olive);
            color: var(--olive-fg);
            border: 2px solid var(--ink);
            border-radius: 1.75rem;
            padding: clamp(1.35rem, 4vw, 2.75rem);
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
            transition: background-color 0.28s ease;
        }}

        .detective-hud {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.85rem;
        }}

        .hud-badges {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .hud-pill {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.35rem 0.9rem;
            font-family: var(--font-mono);
            font-size: 0.8rem;
            font-weight: 700;
        }}

        .hud-pill.streak {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .quiz-scope-wrap {{
            min-width: 15rem;
        }}

        .case-card {{
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 1.25rem;
            padding: clamp(1.25rem, 3vw, 2rem);
            box-shadow: 0 6px 0 var(--shadow);
            transform: rotate(-0.5deg);
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }}

        .case-type-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .case-type-pill {{
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            background: var(--stone);
            color: var(--stone-fg);
            border: 2px solid var(--ink);
            border-radius: 999px;
            padding: 0.2rem 0.75rem;
        }}

        .case-prompt {{
            font-size: clamp(1.08rem, 2.2vw, 1.32rem);
            font-weight: 700;
            line-height: 1.5;
            color: var(--ink);
        }}

        .case-web-chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.25rem;
        }}

        .case-web-chip {{
            background: var(--teal);
            color: var(--teal-fg);
            border: 2px solid var(--ink);
            border-radius: 999px;
            padding: 0.25rem 0.8rem;
            font-weight: 800;
            font-size: 0.9rem;
        }}

        .case-hint-box {{
            display: none;
            background: var(--surface-alt);
            border: 2px dashed var(--border);
            border-radius: 0.85rem;
            padding: 0.75rem 1rem;
            font-size: 0.92rem;
            font-weight: 600;
        }}

        .case-hint-box.visible {{
            display: block;
        }}

        .quiz-options {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 0.85rem;
        }}

        .quiz-option {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1rem;
            padding: 1rem 1.2rem;
            box-shadow: 0 5px 0 var(--shadow);
            cursor: pointer;
            text-align: left;
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
            transition: transform 0.12s, box-shadow 0.12s, background 0.15s;
        }}

        .quiz-option:hover:not(:disabled) {{
            transform: translateY(-2px);
            box-shadow: 0 7px 0 var(--shadow);
            background: var(--surface-alt);
        }}

        .quiz-option:active:not(:disabled) {{
            transform: translateY(3px);
            box-shadow: 0 2px 0 var(--shadow);
        }}

        .quiz-option:disabled {{
            cursor: default;
            opacity: 0.72;
        }}

        .quiz-option.correct {{
            background: var(--teal) !important;
            color: var(--teal-fg) !important;
            opacity: 1 !important;
        }}

        .quiz-option.wrong {{
            background: var(--terracotta) !important;
            color: var(--terracotta-fg) !important;
            opacity: 1 !important;
            animation: shake 0.28s ease;
        }}

        .quiz-option.correct .quiz-option-sub,
        .quiz-option.wrong .quiz-option-sub {{
            color: inherit;
            opacity: 0.85;
        }}

        @keyframes shake {{
            0%, 100% {{ transform: translateX(0); }}
            25% {{ transform: translateX(-6px); }}
            75% {{ transform: translateX(6px); }}
        }}

        .quiz-option-title {{
            font-family: var(--font-display);
            font-size: 1rem;
            font-weight: 700;
        }}

        .quiz-option-sub {{
            font-family: var(--font-mono);
            font-size: 0.74rem;
            color: var(--muted);
        }}

        .quiz-feedback {{
            display: none;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1.25rem;
            padding: 1.35rem 1.5rem;
            gap: 1rem;
            flex-direction: column;
        }}

        .quiz-feedback.visible {{
            display: flex;
        }}

        .feedback-top {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
        }}

        .stamp {{
            display: inline-block;
            font-size: clamp(1.15rem, 2.5vw, 1.55rem);
            font-weight: 800;
            padding: 0.25rem 0.9rem;
            border: 3px solid var(--ink);
            border-radius: 0.6rem;
            transform: rotate(-2deg);
        }}

        .stamp.win {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .stamp.miss {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
        }}

        .feedback-story {{
            font-size: 0.98rem;
            line-height: 1.6;
            color: var(--ink);
        }}

        .feedback-actions {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            align-items: center;
        }}

        /* Ticket Summary & Compass Result */
        .ticket {{
            background: var(--surface);
            color: var(--ink);
            border: 2px dashed var(--border);
            border-radius: 1.25rem;
            padding: clamp(1.35rem, 3.5vw, 2.25rem);
            display: flex;
            flex-direction: column;
            gap: 1.1rem;
        }}

        .ticket-eyebrow {{
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--muted);
        }}

        .ticket-rank {{
            font-size: clamp(1.45rem, 3.6vw, 2.2rem);
            font-weight: 800;
            line-height: 1.1;
        }}

        .ticket-stats {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.65rem;
        }}

        .caught-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .caught-chip {{
            background: var(--surface-alt);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.35rem 0.85rem;
            font-weight: 700;
            font-size: 0.86rem;
            cursor: pointer;
            transition: background 0.14s, transform 0.12s;
        }}

        .caught-chip:hover {{
            background: var(--olive);
            color: var(--olive-fg);
            transform: translateY(-1px);
        }}

        /* Mode 2: Compass */
        .compass-board {{
            --cbg: var(--olive);
            --cfg: var(--olive-fg);
            background: var(--cbg);
            color: var(--cfg);
            border: 2px solid var(--ink);
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 4vw, 2.75rem);
            display: grid;
            grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr);
            gap: 1.75rem;
            align-items: start;
            transition: background 0.35s ease, color 0.35s ease;
        }}

        .compass-board[data-weather="warm"] {{
            --cbg: var(--olive);
            --cfg: var(--olive-fg);
        }}

        .compass-board[data-weather="mixed"] {{
            --cbg: var(--moss);
            --cfg: var(--moss-fg);
        }}

        .compass-board[data-weather="storm"] {{
            --cbg: var(--terracotta);
            --cfg: var(--terracotta-fg);
        }}

        .compass-controls {{
            display: flex;
            flex-direction: column;
            gap: 1.1rem;
        }}

        .compass-controls h2 {{
            font-size: clamp(1.45rem, 3.2vw, 2.1rem);
            line-height: 1.1;
        }}

        .compass-lead {{
            opacity: 0.9;
            font-size: 0.98rem;
        }}

        .compass-field label {{
            display: block;
            font-weight: 800;
            font-size: 0.88rem;
            margin-bottom: 0.45rem;
        }}

        .compass-neighbors {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.5rem;
            padding-top: 0.5rem;
            border-top: 2px dashed var(--muted);
        }}

        .compass-neighbors-label {{
            font-family: var(--font-mono);
            font-size: 0.76rem;
            color: var(--muted);
            font-weight: 700;
            text-transform: uppercase;
            margin-right: 0.25rem;
        }}

        /* ================= GUIDE / ABOUT BOOK VIEW ================= */
        .guide-intro {{
            padding-top: 0.75rem;
            display: flex;
            flex-direction: column;
            gap: 0.75rem;
        }}

        .guide-intro h2 {{
            font-size: clamp(1.75rem, 4.5vw, 2.8rem);
            line-height: 1.05;
        }}

        .guide-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 1.25rem;
        }}

        .guide-card {{
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 3.5vw, 2.2rem);
            background: var(--bg);
            color: var(--fg);
            border: 2px solid var(--ink);
            display: flex;
            flex-direction: column;
            gap: 0.85rem;
        }}

        .guide-card.g1 {{ --bg: var(--teal); --fg: var(--teal-fg); }}
        .guide-card.g2 {{ --bg: var(--olive); --fg: var(--olive-fg); }}
        .guide-card.g3 {{ --bg: var(--terracotta); --fg: var(--terracotta-fg); }}
        .guide-card.g4 {{ --bg: var(--moss); --fg: var(--moss-fg); }}

        .guide-num {{
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 700;
            opacity: 0.85;
        }}

        .guide-card h3 {{
            font-size: clamp(1.15rem, 2.2vw, 1.45rem);
            line-height: 1.18;
        }}

        .guide-card p {{
            font-size: 0.96rem;
            line-height: 1.6;
            opacity: 0.95;
        }}

        .guide-matrix-box {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 1.75rem;
            padding: clamp(1.4rem, 3.5vw, 2.25rem);
            box-shadow: 0 6px 0 var(--shadow);
            display: flex;
            flex-direction: column;
            gap: 1.15rem;
        }}

        .matrix-pills {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr));
            gap: 0.85rem;
        }}

        .matrix-btn {{
            background: var(--bg);
            color: var(--fg);
            border: 2px solid var(--ink);
            border-radius: 1rem;
            padding: 1rem 1.15rem;
            box-shadow: 0 4px 0 var(--ink);
            cursor: pointer;
            text-align: left;
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
            transition: transform 0.14s;
        }}

        .matrix-btn:hover {{
            transform: translateY(-2px);
        }}

        .matrix-btn strong {{
            font-family: var(--font-display);
            font-size: 0.95rem;
        }}

        .matrix-btn span {{
            font-size: 0.84rem;
            opacity: 0.9;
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
            background: var(--surface);
            color: var(--ink);
            border: 3px solid var(--border);
            border-radius: 1.75rem;
            box-shadow: 8px 8px 0 var(--shadow);
            max-width: 44rem;
            width: 100%;
            display: flex;
            flex-direction: column;
            transform: translateY(18px) scale(0.97);
            transition: transform 0.2s ease;
            max-height: 90vh;
            overflow: hidden;
            position: relative;
        }}

        .modal-bg-art {{
            display: none;
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center 28%;
            z-index: 0;
            pointer-events: none;
            transition: transform 0.35s ease;
        }}

        .modal-box.has-bg-art .modal-bg-art {{
            display: block;
        }}

        /* Subtle continuous scrim across full card so photo stays sharp & visible everywhere */
        .modal-box.has-bg-art::after {{
            content: "";
            position: absolute;
            inset: 0;
            z-index: 1;
            pointer-events: none;
            background: linear-gradient(
                to bottom,
                rgba(14, 14, 14, 0.14) 0%,
                rgba(14, 14, 14, 0.38) 38%,
                rgba(14, 14, 14, 0.62) 100%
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
            padding: 1.4rem 1.75rem 1.35rem;
            border-bottom: 2px solid var(--ink);
            background: var(--teal);
            color: var(--teal-fg);
            display: flex;
            flex-direction: column;
            gap: 0.75rem;
            transition: background 0.25s ease;
        }}

        .modal-header-band[data-valence="pos"] {{
            background: var(--teal);
            color: var(--teal-fg);
        }}

        .modal-header-band[data-valence="mix"] {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-header-band[data-valence="neg"] {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
        }}

        /* Full-bleed portrait mode inside dossier card */
        .modal-box.has-bg-art .modal-header-band {{
            min-height: 11.5rem;
            padding-bottom: 0.9rem;
            justify-content: space-between;
            border-bottom: 0;
            background: transparent;
            color: #ffffff;
        }}

        .modal-box.has-bg-art .modal-header-band h2 {{
            color: #ffffff;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.65);
        }}

        .modal-header-bottom {{
            display: flex;
            flex-direction: column;
            gap: 0.65rem;
            transition: opacity 0.22s ease;
        }}

        .modal-top-bar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.55rem;
        }}

        .modal-top-right {{
            margin-left: auto;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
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

        .modal-back-btn {{
            display: none;
            font-family: var(--font-body);
            font-size: 0.82rem;
            font-weight: 800;
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.3rem 0.85rem;
            box-shadow: 0 3px 0 var(--shadow);
            cursor: pointer;
        }}

        .modal-back-btn.visible {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }}

        .modal-close {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 50%;
            width: 2.5rem;
            height: 2.5rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-size: 1.35rem;
            font-weight: 700;
            box-shadow: 0 3px 0 var(--shadow);
            flex-shrink: 0;
        }}

        .modal-close:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-header-band h2 {{
            font-size: clamp(1.5rem, 3.8vw, 2.15rem);
            line-height: 1.08;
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
            padding-top: 0.65rem;
            color: #ffffff;
        }}

        .modal-box.has-bg-art .dossier-label {{
            color: rgba(255, 255, 255, 0.85);
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.65);
        }}

        .modal-box.has-bg-art .dossier-summary {{
            color: #ffffff;
            text-shadow: 0 1px 8px rgba(0, 0, 0, 0.72);
        }}

        .modal-box.has-bg-art .dossier-history-card {{
            background: rgba(16, 16, 16, 0.36);
            border-color: rgba(255, 255, 255, 0.32);
            border-left-color: var(--olive);
            color: #ffffff;
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.45);
            backdrop-filter: blur(3px);
            -webkit-backdrop-filter: blur(3px);
        }}

        .modal-box.has-bg-art .dossier-manifest {{
            background: rgba(16, 16, 16, 0.34);
            border-color: rgba(255, 255, 255, 0.42);
            color: #ffffff;
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.45);
            backdrop-filter: blur(3px);
            -webkit-backdrop-filter: blur(3px);
        }}

        .modal-box.has-bg-art .see-also-chip {{
            background: rgba(255, 255, 255, 0.9);
            color: #141414;
            border-color: #141414;
        }}

        .modal-box.has-bg-art .see-also-chip:hover {{
            background: var(--olive);
            color: var(--olive-fg);
        }}

        .modal-box.peek-art .modal-content-wrap,
        .modal-box.peek-art .modal-header-bottom {{
            opacity: 0;
            pointer-events: none;
        }}

        .modal-box.peek-art .modal-header-band {{
            background: transparent;
            border-bottom-color: transparent;
        }}

        .modal-box.peek-art .modal-bg-art {{
            transform: scale(1.02);
        }}

        .dossier-block {{
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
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
            font-size: 1.08rem;
            font-weight: 600;
            line-height: 1.6;
            color: var(--ink);
        }}

        .dossier-history-card {{
            background: var(--surface-alt);
            border: 2px solid var(--border);
            border-left-width: 6px;
            border-left-color: var(--teal);
            border-radius: 1rem;
            padding: 1.05rem 1.2rem;
            font-size: 0.98rem;
            line-height: 1.65;
        }}

        .dossier-manifest {{
            background: var(--olive-soft);
            border: 2px dashed var(--moss);
            border-radius: 1rem;
            padding: 0.95rem 1.15rem;
            font-size: 0.96rem;
            line-height: 1.58;
        }}

        .see-also-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.2rem;
        }}

        .see-also-chip {{
            background: var(--surface);
            color: var(--ink);
            border: 2px solid var(--border);
            border-radius: 999px;
            padding: 0.34rem 0.85rem;
            font-family: var(--font-body);
            font-size: 0.86rem;
            font-weight: 700;
            box-shadow: 0 3px 0 var(--shadow);
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            transition: background 0.14s, transform 0.12s;
        }}

        .see-also-chip:hover {{
            background: var(--olive);
            color: var(--olive-fg);
            transform: translateY(-1px);
        }}

        .see-also-dot {{
            width: 0.55rem;
            height: 0.55rem;
            border-radius: 2px;
            border: 1.5px solid var(--ink);
        }}

        /* ================= SITE FOOTER ================= */
        .site-footer {{
            margin-top: 1.5rem;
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
            transition: color 0.15s;
        }}

        .footer-link-btn:hover {{
            color: var(--olive);
            text-decoration: underline;
        }}

        .footer-progress-card {{
            background: #1f1e1c;
            border: 2px solid var(--teal);
            border-radius: 1rem;
            padding: 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.7rem;
        }}

        .footer-progress-bar {{
            width: 100%;
            height: 0.65rem;
            background: #141414;
            border: 1.5px solid #555;
            border-radius: 999px;
            overflow: hidden;
        }}

        .footer-progress-fill {{
            height: 100%;
            width: 0%;
            background: var(--olive);
            transition: width 0.3s ease;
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

        /* Floating Scroll to Top */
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
            transition: opacity 0.2s, transform 0.2s, visibility 0.2s, background 0.15s;
            z-index: 90;
            box-shadow: 0 4px 0 var(--ink);
        }}

        .scroll-to-top.visible {{
            opacity: 1;
            visibility: visible;
        }}

        .scroll-to-top:hover {{
            background: var(--terracotta);
            color: var(--terracotta-fg);
            transform: translateY(-3px);
            box-shadow: 0 6px 0 var(--ink);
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
            }}
            .nav-tab {{
                flex: 1;
                justify-content: center;
                padding: 0.45rem 0.5rem;
                font-size: 0.82rem;
            }}
            .hero-top-grid {{
                grid-template-columns: 1fr;
            }}
            .hero-carousel {{
                justify-self: center;
                max-width: 24rem;
            }}
            .controls-bar {{
                grid-template-columns: 1fr;
            }}
            .compass-board {{
                grid-template-columns: 1fr;
            }}
            .guide-grid {{
                grid-template-columns: 1fr;
            }}
            .footer-grid {{
                grid-template-columns: 1fr;
            }}
        }}

        @media (max-width: 640px) {{
            .header-random-btn {{
                display: none;
            }}
            .theme-label-text {{
                display: none;
            }}
            .quiz-options {{
                grid-template-columns: 1fr;
            }}
            .modal-header-band {{
                padding: 1.15rem 1.25rem;
            }}
            .modal-content-wrap {{
                padding: 1.15rem 1.25rem 1.45rem;
            }}
            .progress-mini-bar {{
                display: none;
            }}
            .nav-pill-tag {{
                display: none;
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
            <button type="button" class="brand-btn" onclick="switchView('encyclopedia', true)" aria-label="Амае — на початок">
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
            </button>

            <nav class="header-nav" aria-label="Основна навігація">
                <button type="button" class="nav-tab active" data-view="encyclopedia" onclick="switchView('encyclopedia')">Енциклопедія</button>
                <button type="button" class="nav-tab" data-view="game" onclick="switchView('game')">Грати <span class="nav-pill-tag">2 режими</span></button>
                <button type="button" class="nav-tab" data-view="guide" onclick="switchView('guide')">Про книгу</button>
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
                <button type="button" class="progress-pill" onclick="filterDiscoveredToggle()" title="Твоя колекція досліджених емоцій">
                    <span class="progress-mini-bar" aria-hidden="true"><span class="progress-mini-fill" id="headerProgressFill"></span></span>
                    <span id="headerProgressText">0 / 154</span>
                </button>
                <button type="button" class="header-random-btn" onclick="randomEmotion()">Випадкова</button>
            </div>
        </header>

        <!-- VIEW 1: ENCYCLOPEDIA -->
        <main id="view-encyclopedia" class="view-panel active">
            <section class="hero">
                <div class="hero-top-grid">
                    <div class="hero-copy">
                        <span class="hero-eyebrow">Енциклопедія людських емоцій · 154 записи · {cultural_count} культурних термінів</span>
                        <h1>Амае</h1>
                        <p class="hero-desc">Інтерактивний польовий довідник «емоційної погоди» за книгою Тіффані Вотт Сміт <b>«Книга людських емоцій»</b>. Досліджуйте історії, культурні ритуали й тонкі відтінки внутрішніх станів — та збирайте власну колекцію почуттів.</p>
                        <div class="hero-cta-group">
                            <button type="button" class="tactile-btn" onclick="switchView('game')">Зіграти в Ловця погоди →</button>
                            <button type="button" class="tactile-btn secondary" onclick="randomEmotion()">Випадкова емоція</button>
                        </div>
                    </div>

                    <div class="hero-carousel" id="heroCarousel" role="region" aria-roledescription="carousel" aria-label="Галерея облич емоцій">
                        <div class="carousel-stage" id="carouselStage" onclick="openActiveCarouselEmotion()" title="Натисни, щоб відкрити досьє цієї емоції">
                            <div class="carousel-overlay-top">
                                <span class="carousel-counter" id="carouselCounter">01 / {total_slides_str}</span>
                                <div class="carousel-arrows">
                                    <button type="button" class="carousel-arrow" aria-label="Попередня емоція" onclick="event.stopPropagation(); stepCarousel(-1);">←</button>
                                    <button type="button" class="carousel-arrow" aria-label="Наступна емоція" onclick="event.stopPropagation(); stepCarousel(1);">→</button>
                                </div>
                            </div>
                            <img id="carouselImgA" src="{first_slide['img']}" alt="{escape_html(first_slide['title'])} — 3D портрет емоції" class="carousel-slide active">
                            <img id="carouselImgB" src="" alt="" class="carousel-slide">
                        </div>
                        <div class="carousel-progress-track" aria-hidden="true">
                            <div class="carousel-progress-bar" id="carouselProgressBar"></div>
                        </div>
                        <div class="carousel-footer">
                            <div class="carousel-title-row">
                                <span class="carousel-title" id="carouselTitle">{escape_html(first_slide['title'])}</span>
                                <button type="button" class="carousel-open-btn" onclick="openActiveCarouselEmotion()">Досьє →</button>
                            </div>
                            <p class="carousel-caption" id="carouselCaption">{escape_html(first_slide['summary'])}</p>
                            <div class="carousel-bottom-row">
                                <span class="carousel-origin" id="carouselOrigin">{escape_html(first_slide['origin'])}</span>
                                <button type="button" class="carousel-shuffle-btn" onclick="shuffleCarousel()" title="Показати випадковий портрет">Перемішати ↻</button>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="controls-bar">
                    <input type="text" id="searchInput" class="search-input" placeholder="Пошук за назвою, країною, ритуалом чи відчуттям..." oninput="filterEmotions()">
                    <select id="valenceFilter" class="styled-select" aria-label="Фільтр за валентністю" onchange="filterEmotions()">
                        <button><selectedcontent></selectedcontent></button>
                        <option value="all"><span class="chip" style="--c: var(--moss)"></span>Усі валентності</option>
                        <option value="pos"><span class="chip" style="--c: var(--teal)"></span>Позитивні</option>
                        <option value="mix"><span class="chip" style="--c: var(--olive)"></span>Змішані</option>
                        <option value="neg"><span class="chip" style="--c: var(--terracotta)"></span>Негативні</option>
                    </select>
                    <select id="scopeFilter" class="styled-select" aria-label="Фільтр за фокусом" onchange="filterEmotions()">
                        <button><selectedcontent></selectedcontent></button>
                        <option value="all"><span class="chip" style="--c: var(--ink)"></span>Усі 154 емоції</option>
                        <option value="cultural"><span class="chip" style="--c: var(--terracotta)"></span>Культурні й неперекладні</option>
                        <option value="undiscovered"><span class="chip" style="--c: var(--stone)"></span>Ще не досліджені</option>
                        <option value="discovered"><span class="chip" style="--c: var(--teal)"></span>Вже в колекції</option>
                    </select>
                </div>

                <div class="results-meta">
                    <span id="resultsCountText">Показано: 154 зі 154 емоцій</span>
                    <button type="button" id="clearFiltersBtn" class="clear-filters-btn" onclick="resetFilters()">Скинути фільтри</button>
                </div>
            </section>

{sections_html}
            <div id="emptyState" class="empty-state">За цим запитом емоцій не знайдено. Спробуй інше слово або скинь фільтри.</div>
        </main>

        <!-- VIEW 2: GAME -->
        <section id="view-game" class="view-panel" aria-label="Гра Ловець емоційної погоди">
            <div class="game-top-switch">
                <div>
                    <span class="hero-eyebrow">Інтерактивна гра за книгою</span>
                    <h2 style="font-size: clamp(1.65rem, 4vw, 2.6rem); margin-top: 0.55rem;">Ловець емоційної погоди</h2>
                </div>
                <div class="game-mode-tabs">
                    <button type="button" class="mode-pill active" data-mode="detective" onclick="switchGameMode('detective')">1. Емоційний детектив</button>
                    <button type="button" class="mode-pill" data-mode="compass" onclick="switchGameMode('compass')">2. Компас мого стану</button>
                </div>
            </div>

            <!-- MODE 1: DETECTIVE QUIZ -->
            <div id="mode-detective" class="game-subpanel active">
                <div class="detective-board">
                    <div class="detective-hud">
                        <div class="hud-badges">
                            <span class="hud-pill" id="quizStepPill">Питання 1 / 7</span>
                            <span class="hud-pill" id="quizScorePill">Очки: 0</span>
                            <span class="hud-pill streak" id="quizStreakPill">Серія ×0</span>
                        </div>
                        <div class="quiz-scope-wrap">
                            <select id="quizPoolSelect" class="styled-select" aria-label="Колода запитань" onchange="startQuiz()">
                                <button><selectedcontent></selectedcontent></button>
                                <option value="all"><span class="chip" style="--c: var(--moss)"></span>Усі 154 емоції</option>
                                <option value="cultural"><span class="chip" style="--c: var(--terracotta)"></span>Культурні й неперекладні</option>
                                <option value="undiscovered"><span class="chip" style="--c: var(--teal)"></span>Ще не досліджені</option>
                            </select>
                        </div>
                    </div>

                    <div id="quizPlayArea" style="display: flex; flex-direction: column; gap: 1.25rem;">
                        <div class="case-card">
                            <div class="case-type-row">
                                <span class="case-type-pill" id="caseTypePill">ЖИТТЄВА СЦЕНА</span>
                                <button type="button" class="tactile-btn secondary" id="hintBtn" style="padding: 0.35rem 0.9rem; font-size: 0.82rem; box-shadow: 0 3px 0 var(--ink);" onclick="revealHint()">Підказка з книги</button>
                            </div>
                            <p class="case-prompt" id="casePrompt"></p>
                            <div class="case-web-chips" id="caseWebChips" style="display: none;"></div>
                            <div class="case-hint-box" id="caseHintBox"></div>
                        </div>

                        <div class="quiz-options" id="quizOptions"></div>

                        <div class="quiz-feedback" id="quizFeedback">
                            <div class="feedback-top">
                                <span class="stamp" id="feedbackStamp">ТОЧНО В ЦІЛЬ!</span>
                                <span class="modal-pill" id="feedbackOriginPill"></span>
                            </div>
                            <div class="game-portrait-row">
                                <img id="feedbackPortrait" class="game-portrait-img" alt="">
                                <p class="feedback-story" id="feedbackStory"></p>
                            </div>
                            <div class="feedback-actions">
                                <button type="button" class="tactile-btn dark" id="nextQuestionBtn" onclick="nextQuizQuestion()">Наступне питання →</button>
                                <button type="button" class="tactile-btn secondary" id="openSolvedDossierBtn">Відкрити повне досьє</button>
                            </div>
                        </div>
                    </div>

                    <div id="quizResultArea" style="display: none;">
                        <div class="ticket">
                            <span class="ticket-eyebrow">КВИТОК СПОСТЕРІГАЧА · ПАРТІЯ ЗАВЕРШЕНА</span>
                            <div class="ticket-rank" id="ticketRank">Польовий дослідник</div>
                            <div class="ticket-stats">
                                <span class="hud-pill" id="ticketScore">Результат: 0 / 7</span>
                                <span class="hud-pill streak" id="ticketMaxStreak">Найкраща серія: ×0</span>
                                <span class="hud-pill" id="ticketTotalCollection">Колекція: 0 / 154</span>
                            </div>
                            <div>
                                <div class="dossier-label" style="margin-bottom: 0.5rem;">Емоції цієї партії (натисни, щоб відкрити досьє):</div>
                                <div class="caught-list" id="ticketCaughtList"></div>
                            </div>
                            <div class="feedback-actions">
                                <button type="button" class="tactile-btn" onclick="startQuiz()">Зіграти нову партію</button>
                                <button type="button" class="tactile-btn secondary" onclick="switchGameMode('compass')">Спробувати Компас стану</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- MODE 2: COMPASS -->
            <div id="mode-compass" class="game-subpanel">
                <div class="compass-board" id="compassBoard" data-weather="warm">
                    <div class="compass-controls">
                        <h2>Компас мого стану</h2>
                        <p class="compass-lead">«Спробуй описати, що саме ти відчуваєш просто зараз» — обери три координати внутрішньої погоди, і книга підкаже найточніше слово.</p>

                        <div class="compass-field">
                            <label for="compassFocus">1. Де зараз фокус твого стану?</label>
                            <select id="compassFocus" class="styled-select" onchange="updateCompass(true)">
                                <button><selectedcontent></selectedcontent></button>
                                <option value="self"><span class="chip" style="--c: var(--teal)"></span>Глибоко всередині, про сенс і себе</option>
                                <option value="social"><span class="chip" style="--c: var(--terracotta)"></span>У стосунках і взаємодії з іншими</option>
                                <option value="body"><span class="chip" style="--c: var(--moss)"></span>У тілі або конкретній миттєвій ситуації</option>
                                <option value="time"><span class="chip" style="--c: var(--stone)"></span>У часі — минуле, очікування чи прощання</option>
                            </select>
                        </div>

                        <div class="compass-field">
                            <label for="compassWeather">2. Яка «погода» всередині?</label>
                            <select id="compassWeather" class="styled-select" onchange="updateCompass(true)">
                                <button><selectedcontent></selectedcontent></button>
                                <option value="warm"><span class="chip" style="--c: var(--olive)"></span>Ясно, тепло, світлий потік</option>
                                <option value="mixed"><span class="chip" style="--c: var(--moss)"></span>Мінлива хмарність, солодко-гірко, на межі</option>
                                <option value="storm"><span class="chip" style="--c: var(--terracotta)"></span>Туман, гроза, важкість або напруга</option>
                            </select>
                        </div>

                        <div class="compass-field">
                            <label for="compassImpulse">3. Який внутрішній імпульс переважає?</label>
                            <select id="compassImpulse" class="styled-select" onchange="updateCompass(true)">
                                <button><selectedcontent></selectedcontent></button>
                                <option value="still"><span class="chip" style="--c: var(--stone)"></span>Завмерти, вдивлятися й спостерігати</option>
                                <option value="connect"><span class="chip" style="--c: var(--teal)"></span>Наблизитись, обійняти або розділити</option>
                                <option value="retreat"><span class="chip" style="--c: var(--moss)"></span>Сховатись, відступити чи захиститись</option>
                                <option value="act"><span class="chip" style="--c: var(--terracotta)"></span>Діяти, вирватись, змінити ситуацію</option>
                            </select>
                        </div>
                    </div>

                    <div class="ticket" id="compassResultTicket">
                        <span class="ticket-eyebrow" id="compassEyebrow">ТВОЯ ЕМОЦІЙНА ПОГОДА ЗАРАЗ</span>
                        <div class="game-portrait-row">
                            <img id="compassPortrait" class="game-portrait-img" alt="">
                            <div class="ticket-rank" id="compassTitle">—</div>
                        </div>
                        <div class="modal-meta-pills">
                            <span class="modal-pill" id="compassOrigin">—</span>
                            <span class="modal-pill" id="compassValence">—</span>
                        </div>
                        <p class="dossier-summary" id="compassSummary"></p>
                        <p class="dossier-manifest" id="compassManifest"></p>
                        <div class="feedback-actions">
                            <button type="button" class="tactile-btn yellow" id="compassOpenDossierBtn">Відкрити повне досьє</button>
                            <button type="button" class="tactile-btn secondary" onclick="cycleCompassMatch()">Інший відтінок ↻</button>
                        </div>
                        <div class="compass-neighbors" id="compassNeighbors"></div>
                    </div>
                </div>
            </div>
        </section>

        <!-- VIEW 3: GUIDE / ABOUT BOOK -->
        <section id="view-guide" class="view-panel" aria-label="Польовий довідник за книгою">
            <div class="guide-intro">
                <span class="hero-eyebrow">За вступом до «Книги людських емоцій» Тіффані Вотт Сміт</span>
                <h2>Польовий довідник емоційної погоди</h2>
                <p class="hero-desc">Чотири головні ідеї книги, які змінюють погляд на те, як народжуються, змінюються і називаються наші почуття.</p>
            </div>

            <div class="guide-grid">
                <article class="guide-card g1">
                    <span class="guide-num">ІДЕЯ 01 · МЕТАФОРА НЕБА</span>
                    <h3>Хмари Джона Констебла</h3>
                    <p>У 1821 році художник Джон Констебл годинами замальовував хмари на пустищах Гемпстеда й намагався розкласти їх за метеорологічними таблицями. Та хмари постійно перетікають одна в одну й змінюють форму. Так само і наша «емоційна погода»: готуючи сюрприз близькій людині, ми одночасно відчуваємо передчуття, пустотливу радість і тінь тривоги. Класифікація — це зручний компас, а не жорстка клітка.</p>
                </article>
                <article class="guide-card g2">
                    <span class="guide-num">ІДЕЯ 02 · ІСТОРІЯ ПОНЯТТЯ</span>
                    <h3>До 1830 року «емоцій» не існувало</h3>
                    <p>Наші предки переживали не «емоції», а «пристрасті», «рухи душі» чи «моральні почуття». Від античності до Ренесансу лікарі пояснювали їх балансом чотирьох гуморів — крові, жовтої жовчі, чорної жовчі та флегми. Саме слово «емоція» закріпив філософ Томас Браун лише на початку XIX століття, а згодом Дарвін довів їхню еволюційну роль, а Фройд відкрив несвідомі «відтінки почуттів».</p>
                </article>
                <article class="guide-card g3">
                    <span class="guide-num">ІДЕЯ 03 · КУЛЬТУРА Й КОНТЕКСТ</span>
                    <h3>Моргання проти підморгування</h3>
                    <p>Антрополог Кліффорд Гірц запитував: у чому різниця між випадковим кліпанням і підморгуванням? Фізіологічно це одне й те саме скорочення м'яза, але без культурного контексту — «щільного опису» — ми не зрозуміємо сенсу. Прискорене серцебиття для біржового трейдера є «адреналіном», для середньовічного ченця — «священним трепетом», а для народу пінтупі — передчуттям чужої помсти.</p>
                </article>
                <article class="guide-card g4">
                    <span class="guide-num">ІДЕЯ 04 · СИЛА СЛОВА</span>
                    <h3>Як назва змінює переживання</h3>
                    <p>Коли ми дізнаємося точне слово для дивного стану, воно може приручити його або зробити помітнішим. Втрата орієнтирів після від'їзду гостей (<em>авумбук</em>), ранкова хандра (<em>матутоліпея</em>) чи відчуття, що «все йде шкереберть» (<em>ампті</em>), раптом стають зрозумілими й людяними. Назвавши хмару на небі, ми перестаємо належати їй безроздільно.</p>
                </article>
            </div>

            <div class="guide-matrix-box">
                <div>
                    <span class="dossier-label">АРХІТЕКТУРА БАЗИ · 4 РІВНІ АБСТРАКТНОСТІ</span>
                    <h3 style="font-size: 1.35rem; margin-top: 0.25rem;">Обери рівень і занурся в енциклопедію</h3>
                </div>
                <div class="matrix-pills">
                    <button type="button" class="matrix-btn" style="--bg: var(--teal); --fg: var(--teal-fg);" onclick="jumpToCategory('cat-1')">
                        <strong>01. Екзистенційні</strong>
                        <span>Сенс, час, любов, відчай, саудаде, ацедія</span>
                    </button>
                    <button type="button" class="matrix-btn" style="--bg: var(--olive); --fg: var(--olive-fg);" onclick="jumpToCategory('cat-2')">
                        <strong>02. Базові</strong>
                        <span>Гнів, лють, страх, спокій, щастя, довіра</span>
                    </button>
                    <button type="button" class="matrix-btn" style="--bg: var(--terracotta); --fg: var(--terracotta-fg);" onclick="jumpToCategory('cat-3')">
                        <strong>03. Соціальні</strong>
                        <span>Амае, літость, шаденфройде, проноя, хвіл</span>
                    </button>
                    <button type="button" class="matrix-btn" style="--bg: var(--stone); --fg: var(--stone-fg);" onclick="jumpToCategory('cat-4')">
                        <strong>04. Фізичні й специфічні</strong>
                        <span>Авумбук, рингзаєті, поклик порожнечі, ілінкс</span>
                    </button>
                </div>
                <div class="feedback-actions">
                    <button type="button" class="tactile-btn" onclick="switchView('game')">Перевірити себе у грі →</button>
                    <button type="button" class="tactile-btn secondary" onclick="switchView('encyclopedia', true)">До всіх 154 емоцій</button>
                </div>
            </div>
        </section>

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
                    <p class="footer-quote">«Лише придивляючись до своїх почуттів, намагаючись упіймати їх, як Джон Констебл ловив хмари, ми можемо справді зрозуміти самих себе».</p>
                    <p class="footer-source">Створено на основі книги Тіффані Вотт Сміт <b>«Книга людських емоцій»</b> (The Book of Human Emotions, Profile Books / Wellcome Collection).</p>
                </div>

                <div class="footer-col">
                    <div class="footer-heading">Швидка навігація</div>
                    <ul class="footer-links">
                        <li><button type="button" class="footer-link-btn" onclick="jumpToCategory('cat-1')">01. Екзистенційні — Абстрактні</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="jumpToCategory('cat-2')">02. Базові — Загальні</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="jumpToCategory('cat-3')">03. Контекстуальні — Соціальні</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="jumpToCategory('cat-4')">04. Високоспецифічні — Фізичні</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="switchView('game'); switchGameMode('detective');">Гра: Емоційний детектив</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="switchView('game'); switchGameMode('compass');">Гра: Компас мого стану</button></li>
                        <li><button type="button" class="footer-link-btn" onclick="switchView('guide', true)">Про книгу · Польовий довідник</button></li>
                    </ul>
                </div>

                <div class="footer-col">
                    <div class="footer-heading">Твоя колекція</div>
                    <div class="footer-progress-card">
                        <div style="display: flex; justify-content: space-between; align-items: baseline;">
                            <span style="font-size: 0.9rem; font-weight: 700;">Досліджено емоцій</span>
                            <span id="footerProgressText" style="font-family: var(--font-mono); color: var(--olive); font-weight: 700;">0 / 154</span>
                        </div>
                        <div class="footer-progress-bar">
                            <div class="footer-progress-fill" id="footerProgressFill"></div>
                        </div>
                        <div class="footer-actions">
                            <button type="button" class="footer-btn accent" onclick="randomEmotion()">Випадкова емоція</button>
                            <button type="button" class="footer-btn" onclick="cycleTheme()">Змінити тему</button>
                            <button type="button" class="footer-btn" onclick="resetCollection()">Скинути прогрес</button>
                            <button type="button" class="footer-btn" onclick="scrollToTop()">Нагору ↑</button>
                        </div>
                    </div>
                </div>
            </div>

            <div class="footer-bottom">
                <span>amae.topolevsky.cloud · 154 емоції</span>
                <span>Повністю українською · Польовий довідник емоційної погоди</span>
            </div>
        </footer>
    </div>

    <button type="button" id="scrollTopBtn" class="scroll-to-top" aria-label="Нагору" onclick="scrollToTop()">↑</button>

    <!-- MODAL DOSSIER -->
    <div class="modal-overlay" id="emotionModal" onclick="closeModal()">
        <div class="modal-box" id="modalBox" role="dialog" aria-modal="true" aria-labelledby="modalTitle" onclick="event.stopPropagation()">
            <img id="modalBgArt" class="modal-bg-art" alt="">
            <div class="modal-header-band" id="modalHeaderBand">
                <div class="modal-top-bar">
                    <button type="button" class="modal-back-btn" id="modalBackBtn" onclick="modalGoBack()">← Назад</button>
                    <div class="modal-top-right">
                        <button type="button" class="modal-peek-btn" id="modalPeekBtn" onclick="toggleModalPeek()" title="Показати або сховати текст поверх портрета">👁 Портрет</button>
                        <button type="button" class="modal-close" aria-label="Закрити" onclick="closeModal()">×</button>
                    </div>
                </div>
                <div class="modal-header-bottom">
                    <h2 id="modalTitle">Назва Емоції</h2>
                    <div class="modal-meta-pills">
                        <span class="modal-pill" id="modalOriginPill">Походження</span>
                        <span class="modal-pill" id="modalValencePill">Валентність</span>
                        <span class="modal-pill" id="modalLevelPill">Рівень</span>
                    </div>
                </div>
            </div>
            <div class="modal-content-wrap">
                <div class="audio-player" id="modalAudioPlayer" role="region" aria-label="Аудіогід емоції">
                    <button type="button" class="audio-play-btn" id="audioPlayBtn" onclick="toggleModalAudio()">▶ Прослухати</button>
                    <input type="range" id="audioSeek" class="audio-seek" min="0" max="100" value="0" aria-label="Перемотка аудіо" oninput="seekModalAudio(this.value)">
                    <span class="audio-time" id="audioTime">0:00 / 0:00</span>
                    <button type="button" class="audio-speed-btn" id="audioSpeedBtn" onclick="cycleAudioSpeed()" title="Швидкість відтворення">1×</button>
                    <audio id="dossierAudio" preload="none"></audio>
                </div>
                <div class="dossier-block">
                    <span class="dossier-label">Що це за почуття</span>
                    <p class="dossier-summary" id="modalSummary"></p>
                </div>
                <div class="dossier-block">
                    <span class="dossier-label">Історія та культура з книги</span>
                    <div class="dossier-history-card" id="modalHistory"></div>
                </div>
                <div class="dossier-block">
                    <span class="dossier-label">Як впізнати у житті та тілі</span>
                    <div class="dossier-manifest" id="modalManifest"></div>
                </div>
                <div class="dossier-block" id="modalSeeAlsoBlock">
                    <span class="dossier-label">Див. також у книзі (натисни, щоб перейти)</span>
                    <div class="see-also-list" id="modalSeeAlsoList"></div>
                </div>
            </div>
        </div>
    </div>

    <script src="emotions-data.js"></script>
    <script>
        const EMOTIONS = window.EMOTIONS_DATA || [];
        const EMOTION_MAP = Object.fromEntries(EMOTIONS.map(e => [e.id, e]));
        const STORAGE_KEY = 'amae_discovered_v1';
        const THEME_STORAGE_KEY = 'amae_theme_idx_v1';

        /* ================= COLOR THEMES (додавайте нові палітри сюди!) =================
           Формат кожної теми:
           {{ name: "Назва", colors: [основний, світлий_нейтральний, теплий_акцент, другий_акцент, глибокий_акцент], pageBg?: "#..." }}
           Контраст тексту (#fff / #141414) і м'які відтінки обчислюються автоматично!
        */
        const COLOR_THEMES = [
            {{
                name: 'Ботаніка',
                colors: ['#1F665A', '#CDC6C3', '#C35036', '#ABA56E', '#5F5A10'],
                pageBg: '#faf8f6'
            }},
            {{
                name: 'Неон Поп',
                colors: ['#2438E8', '#F1EEFC', '#FF6B4A', '#C9F25A', '#2F5D50'],
                pageBg: '#ffffff'
            }},
            {{
                name: 'Теплий папір',
                colors: ['#486789', '#E6E2CF', '#BC4129', '#D9C89E', '#42623E'],
                pageBg: '#f0eddf'
            }},
            {{
                name: 'Кава й бурштин',
                colors: ['#65483D', '#9E8279', '#BC2041', '#FDBF6E', '#564C55'],
                pageBg: '#faf7f5'
            }},
            {{
                name: 'Пилова троянда',
                colors: ['#3A362E', '#DDCACE', '#D45F5F', '#E9A098', '#7C7B6F'],
                pageBg: '#fbf8f9'
            }},
            {{
                name: 'Лісовий сад',
                colors: ['#014022', '#84B09F', '#E45545', '#C98F70', '#6D972E'],
                pageBg: '#f6faf8'
            }},
            {{
                name: 'Морський бриз',
                colors: ['#1B78AF', '#DFE1E0', '#D28782', '#EBC678', '#B4C6D0'],
                pageBg: '#f7f9fa'
            }},
            {{
                name: 'Коріння й гранат',
                colors: ['#3C3229', '#6A5C54', '#E7242D', '#FC5F6A', '#733722'],
                pageBg: '#faf6f5'
            }},
            {{
                name: 'Нічний сад',
                colors: ['#798F60', '#B4AFAC', '#BB4E58', '#B7C397', '#873A46'],
                pageBg: '#171516',
                dark: true
            }},
            {{
                name: 'Хвойний гранат',
                colors: ['#6c0503', '#828c84', '#d02a2a', '#9f7453', '#1e2625'],
                pageBg: '#1e2625',
                dark: true
            }},
            {{
                name: 'Махагоні',
                colors: ['#5a381b', '#818181', '#a0302d', '#c09669', '#3b1615'],
                pageBg: '#3b1615',
                dark: true
            }},
            {{
                name: 'Кедр і мідь',
                colors: ['#4F4B40', '#D2A16E', '#B55E28', '#3F2512', '#232E20'],
                pageBg: '#232E20',
                dark: true
            }}
        ];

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

            // Dynamically tint browser tab favicon to match active color theme
            const fav = document.getElementById('siteFavicon');
            if (fav) {{
                const bg = theme.pageBg || (isDark ? '#171516' : mixColors(c2, '#ffffff', 0.88));
                const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><clipPath id="c"><rect x="4" y="4" width="56" height="56" rx="17"/></clipPath></defs><g clip-path="url(#c)"><rect x="4" y="4" width="56" height="56" fill="${{c4}}"/><circle cx="43" cy="22" r="10.5" fill="${{c3}}" stroke="#141414" stroke-width="3.5"/><path d="M 1 41 C 11 20, 29 21, 38 35 C 45 46, 54 44, 63 34 L 63 63 L 1 63 Z" fill="${{c1}}" stroke="#141414" stroke-width="3.5" stroke-linejoin="round"/><circle cx="22" cy="45" r="5.5" fill="${{bg}}" stroke="#141414" stroke-width="3.2"/></g><rect x="4" y="4" width="56" height="56" rx="17" fill="none" stroke="#141414" stroke-width="4"/></svg>`;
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

        let discoveredSet = new Set();
        let modalHistoryStack = [];
        let currentModalId = null;

        // Load saved collection progress
        try {{
            const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
            if (Array.isArray(saved)) {{
                saved.forEach(id => {{ if (EMOTION_MAP[id]) discoveredSet.add(id); }});
            }}
        }} catch (_) {{}}

        function saveDiscovered() {{
            try {{
                localStorage.setItem(STORAGE_KEY, JSON.stringify(Array.from(discoveredSet)));
            }} catch (_) {{}}
        }}

        function markDiscovered(id) {{
            if (!EMOTION_MAP[id]) return;
            if (!discoveredSet.has(id)) {{
                discoveredSet.add(id);
                saveDiscovered();
                syncDiscoveredUI();
            }}
        }}

        function syncDiscoveredUI() {{
            const count = discoveredSet.size;
            const total = EMOTIONS.length || 154;
            const pct = Math.round((count / total) * 100);

            document.getElementById('headerProgressText').textContent = `${{count}} / ${{total}}`;
            document.getElementById('headerProgressFill').style.width = `${{pct}}%`;
            document.getElementById('footerProgressText').textContent = `${{count}} / ${{total}}`;
            document.getElementById('footerProgressFill').style.width = `${{pct}}%`;

            document.querySelectorAll('.emotion-card').forEach(card => {{
                const isDone = discoveredSet.has(card.dataset.id);
                card.classList.toggle('discovered', isDone);
            }});
        }}

        function resetCollection() {{
            if (discoveredSet.size === 0) return;
            if (confirm('Скинути прогрес усіх досліджених емоцій?')) {{
                discoveredSet.clear();
                saveDiscovered();
                syncDiscoveredUI();
                filterEmotions();
            }}
        }}

        /* ================= NAVIGATION ================= */
        function switchView(viewName, scrollTop = false) {{
            document.querySelectorAll('.view-panel').forEach(p => {{
                p.classList.toggle('active', p.id === `view-${{viewName}}`);
            }});
            document.querySelectorAll('.nav-tab').forEach(tab => {{
                tab.classList.toggle('active', tab.dataset.view === viewName);
            }});
            if (viewName === 'game') {{
                if (!quizState.questions.length) startQuiz();
                if (!compassMatches.length) updateCompass(true);
            }}
            if (scrollTop) {{
                window.scrollTo({{ top: 0, behavior: 'smooth' }});
            }}
        }}

        function jumpToCategory(catId) {{
            switchView('encyclopedia', false);
            resetFilters();
            requestAnimationFrame(() => {{
                const el = document.getElementById(catId);
                if (el) el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
            }});
        }}

        function filterDiscoveredToggle() {{
            switchView('encyclopedia', true);
            const scope = document.getElementById('scopeFilter');
            scope.value = scope.value === 'discovered' ? 'all' : 'discovered';
            filterEmotions();
        }}

        /* ================= MODAL DOSSIER ================= */
        function openEmotionById(id, pushHistory = false) {{
            const emo = EMOTION_MAP[id];
            if (!emo) return;

            if (pushHistory && currentModalId && currentModalId !== id) {{
                modalHistoryStack.push(currentModalId);
            }} else if (!pushHistory) {{
                modalHistoryStack = [];
            }}
            currentModalId = id;
            markDiscovered(id);

            document.getElementById('modalTitle').textContent = emo.title;
            const modalBox = document.getElementById('modalBox');
            const modalBgArt = document.getElementById('modalBgArt');
            const peekBtn = document.getElementById('modalPeekBtn');
            modalBox.classList.remove('peek-art');
            if (peekBtn) peekBtn.textContent = '👁 Портрет';

            const artSrc = emo.image || CAROUSEL_IMAGE_MAP[emo.id];
            if (artSrc) {{
                modalBgArt.src = artSrc;
                modalBgArt.alt = `${{emo.title}} — 3D портрет`;
                modalBox.classList.add('has-bg-art');
            }} else {{
                modalBox.classList.remove('has-bg-art');
                modalBgArt.removeAttribute('src');
            }}

            setupModalAudio(emo);
            document.getElementById('modalOriginPill').textContent = emo.origin;
            document.getElementById('modalValencePill').textContent = emo.valenceLabel;
            document.getElementById('modalLevelPill').textContent = emo.levelTitle;
            document.getElementById('modalSummary').textContent = emo.summary;
            document.getElementById('modalHistory').textContent = emo.history;
            document.getElementById('modalManifest').textContent = emo.manifestation;

            const band = document.getElementById('modalHeaderBand');
            band.dataset.valence = emo.valence;

            const backBtn = document.getElementById('modalBackBtn');
            if (modalHistoryStack.length > 0) {{
                const prevEmo = EMOTION_MAP[modalHistoryStack[modalHistoryStack.length - 1]];
                backBtn.textContent = prevEmo ? `← ${{prevEmo.title}}` : '← Назад';
                backBtn.classList.add('visible');
            }} else {{
                backBtn.classList.remove('visible');
            }}

            const seeBlock = document.getElementById('modalSeeAlsoBlock');
            const seeList = document.getElementById('modalSeeAlsoList');
            seeList.innerHTML = '';
            const links = (emo.seeAlso || []).filter(k => EMOTION_MAP[k]);
            if (links.length > 0) {{
                seeBlock.style.display = 'flex';
                links.forEach(targetId => {{
                    const target = EMOTION_MAP[targetId];
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = 'see-also-chip';
                    const dotColor = target.valence === 'pos' ? 'var(--teal)' : (target.valence === 'neg' ? 'var(--terracotta)' : 'var(--olive)');
                    btn.innerHTML = `<span class="see-also-dot" style="background:${{dotColor}}"></span>`;
                    btn.appendChild(document.createTextNode(target.title));
                    btn.onclick = () => openEmotionById(targetId, true);
                    seeList.appendChild(btn);
                }});
            }} else {{
                seeBlock.style.display = 'none';
            }}

            const modal = document.getElementById('emotionModal');
            modal.classList.add('active');
            document.querySelector('.modal-content-wrap').scrollTop = 0;
            document.body.style.overflow = 'hidden';
        }}

        function modalGoBack() {{
            if (modalHistoryStack.length === 0) return;
            const prevId = modalHistoryStack.pop();
            openEmotionById(prevId, false);
        }}

        function toggleModalPeek() {{
            const modalBox = document.getElementById('modalBox');
            const peekBtn = document.getElementById('modalPeekBtn');
            const isPeeking = modalBox.classList.toggle('peek-art');
            if (peekBtn) peekBtn.textContent = isPeeking ? '✕ Текст' : '👁 Портрет';
        }}

        function closeModal() {{
            stopModalAudio();
            document.getElementById('emotionModal').classList.remove('active');
            document.getElementById('modalBox').classList.remove('peek-art');
            document.body.style.overflow = '';
            currentModalId = null;
            modalHistoryStack = [];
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

        function setupModalAudio(emo) {{
            stopModalAudio();
            const wrap = document.getElementById('modalAudioPlayer');
            const audio = document.getElementById('dossierAudio');
            const timeEl = document.getElementById('audioTime');
            if (emo && emo.audio) {{
                currentAudioSrc = emo.audio;
                audio.removeAttribute('src');
                audio.load();
                const dur = emo.audioDuration ? fmtAudioTime(emo.audioDuration) : '0:30';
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
            if (e.key === 'Escape') closeModal();
        }});

        function randomEmotion() {{
            const visibleCards = Array.from(document.querySelectorAll('.emotion-card')).filter(
                c => c.style.display !== 'none'
            );
            const activeEnc = document.getElementById('view-encyclopedia').classList.contains('active');
            if (activeEnc && visibleCards.length > 0) {{
                const pick = visibleCards[Math.floor(Math.random() * visibleCards.length)];
                openEmotionById(pick.dataset.id);
            }} else if (EMOTIONS.length > 0) {{
                const pick = EMOTIONS[Math.floor(Math.random() * EMOTIONS.length)];
                openEmotionById(pick.id);
            }}
        }}

        /* ================= SEARCH & FILTERING ================= */
        function filterEmotions() {{
            const query = document.getElementById('searchInput').value.toLowerCase().trim();
            const valence = document.getElementById('valenceFilter').value;
            const scope = document.getElementById('scopeFilter').value;
            let totalVisible = 0;

            document.querySelectorAll('.emotion-card').forEach(card => {{
                const emo = EMOTION_MAP[card.dataset.id];
                if (!emo) return;

                let matchesQuery = true;
                if (query) {{
                    const haystack = `${{emo.title}} ${{emo.orig}} ${{emo.origin}} ${{emo.summary}} ${{emo.history}} ${{emo.manifestation}}`.toLowerCase();
                    matchesQuery = haystack.includes(query);
                }}

                const matchesValence = valence === 'all' || emo.valence === valence;
                let matchesScope = true;
                if (scope === 'cultural') matchesScope = emo.isCultural;
                else if (scope === 'discovered') matchesScope = discoveredSet.has(emo.id);
                else if (scope === 'undiscovered') matchesScope = !discoveredSet.has(emo.id);

                if (matchesQuery && matchesValence && matchesScope) {{
                    card.style.display = 'flex';
                    totalVisible++;
                }} else {{
                    card.style.display = 'none';
                }}
            }});

            document.querySelectorAll('.category-section').forEach(section => {{
                let sectionVisible = false;
                section.querySelectorAll('.valence-group').forEach(group => {{
                    const hasCard = Array.from(group.querySelectorAll('.emotion-card')).some(c => c.style.display !== 'none');
                    group.style.display = hasCard ? 'flex' : 'none';
                    if (hasCard) sectionVisible = true;
                }});
                section.style.display = sectionVisible ? 'flex' : 'none';
            }});

            document.getElementById('emptyState').style.display = totalVisible === 0 ? 'block' : 'none';
            document.getElementById('resultsCountText').textContent = `Показано: ${{totalVisible}} зі ${{EMOTIONS.length}} емоцій`;
            const hasActiveFilter = Boolean(query) || valence !== 'all' || scope !== 'all';
            document.getElementById('clearFiltersBtn').classList.toggle('visible', hasActiveFilter);
        }}

        function resetFilters() {{
            document.getElementById('searchInput').value = '';
            document.getElementById('valenceFilter').value = 'all';
            document.getElementById('scopeFilter').value = 'all';
            filterEmotions();
        }}

        /* ================= GAME MODE SWITCH ================= */
        function switchGameMode(mode) {{
            document.querySelectorAll('.mode-pill').forEach(p => {{
                p.classList.toggle('active', p.dataset.mode === mode);
            }});
            document.querySelectorAll('.game-subpanel').forEach(p => {{
                p.classList.toggle('active', p.id === `mode-${{mode}}`);
            }});
            if (mode === 'compass') updateCompass(false);
        }}

        /* ================= MODE 1: EMOTION DETECTIVE ================= */
        const QUIZ_LENGTH = 7;
        const QUIZ_TYPE_LABELS = {{
            situation: 'ЖИТТЄВА СЦЕНА',
            ritual: 'КУЛЬТУРНИЙ РИТУАЛ',
            history: 'ІСТОРІЯ З КНИГИ',
            web: 'ПАВУТИНА ЗВ’ЯЗКІВ'
        }};

        let quizState = {{
            questions: [],
            index: 0,
            score: 0,
            streak: 0,
            maxStreak: 0,
            answered: false,
            usedHint: false,
            encountered: []
        }};

        function shuffle(arr) {{
            const a = arr.slice();
            for (let i = a.length - 1; i > 0; i--) {{
                const j = Math.floor(Math.random() * (i + 1));
                [a[i], a[j]] = [a[j], a[i]];
            }}
            return a;
        }}

        function startQuiz() {{
            const poolMode = document.getElementById('quizPoolSelect').value;
            let pool = EMOTIONS.slice();
            if (poolMode === 'cultural') pool = pool.filter(e => e.isCultural);
            else if (poolMode === 'undiscovered') {{
                const und = pool.filter(e => !discoveredSet.has(e.id));
                if (und.length >= QUIZ_LENGTH) pool = und;
            }}

            const selected = shuffle(pool).slice(0, Math.min(QUIZ_LENGTH, pool.length));
            const questions = selected.map((emo, i) => {{
                const canBeWeb = (emo.seeAlso || []).filter(k => EMOTION_MAP[k]).length >= 2;
                const useWeb = canBeWeb && (i === 2 || i === 5);

                // Pick 3 tricky distractors from same valence or level
                const sameBucket = EMOTIONS.filter(e => e.id !== emo.id && (e.valence === emo.valence || e.level === emo.level));
                const distractors = shuffle(sameBucket).slice(0, 3);
                const options = shuffle([emo, ...distractors]);

                return {{
                    target: emo,
                    type: useWeb ? 'web' : (emo.quizType || 'situation'),
                    options
                }};
            }});

            quizState = {{
                questions,
                index: 0,
                score: 0,
                streak: 0,
                maxStreak: 0,
                answered: false,
                usedHint: false,
                encountered: []
            }};

            document.getElementById('quizPlayArea').style.display = 'flex';
            document.getElementById('quizResultArea').style.display = 'none';
            renderQuizQuestion();
        }}

        function renderQuizQuestion() {{
            const q = quizState.questions[quizState.index];
            const total = quizState.questions.length;
            quizState.answered = false;
            quizState.usedHint = false;

            document.getElementById('quizStepPill').textContent = `Питання ${{quizState.index + 1}} / ${{total}}`;
            document.getElementById('quizScorePill').textContent = `Очки: ${{quizState.score}}`;
            document.getElementById('quizStreakPill').textContent = `Серія ×${{quizState.streak}}`;

            document.getElementById('caseTypePill').textContent = QUIZ_TYPE_LABELS[q.type] || 'ЗАГАДКА З КНИГИ';
            const hintBox = document.getElementById('caseHintBox');
            hintBox.classList.remove('visible');
            hintBox.textContent = '';
            document.getElementById('hintBtn').disabled = false;
            document.getElementById('hintBtn').style.opacity = '1';

            const webChips = document.getElementById('caseWebChips');
            if (q.type === 'web') {{
                const linked = q.target.seeAlso.filter(k => EMOTION_MAP[k]).slice(0, 3);
                document.getElementById('casePrompt').textContent =
                    `У книзі ця емоція тісно переплетена з такими станами. Підказка відчуття: «${{q.target.manifestation}}» — яке почуття стоїть у центрі?`;
                webChips.innerHTML = '';
                linked.forEach(k => {{
                    const sp = document.createElement('span');
                    sp.className = 'case-web-chip';
                    sp.textContent = EMOTION_MAP[k].title;
                    webChips.appendChild(sp);
                }});
                webChips.style.display = 'flex';
            }} else {{
                document.getElementById('casePrompt').textContent = q.target.quizPrompt;
                webChips.style.display = 'none';
            }}

            const optsWrap = document.getElementById('quizOptions');
            optsWrap.innerHTML = '';
            q.options.forEach(opt => {{
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'quiz-option';
                btn.dataset.id = opt.id;
                btn.innerHTML = `<span class="quiz-option-title"></span><span class="quiz-option-sub"></span>`;
                btn.querySelector('.quiz-option-title').textContent = opt.title;
                btn.querySelector('.quiz-option-sub').textContent = opt.valenceLabel;
                btn.onclick = () => submitQuizAnswer(opt.id);
                optsWrap.appendChild(btn);
            }});

            document.getElementById('quizFeedback').classList.remove('visible');
        }}

        function revealHint() {{
            if (quizState.answered || quizState.usedHint) return;
            const q = quizState.questions[quizState.index];
            quizState.usedHint = true;
            const hintBox = document.getElementById('caseHintBox');
            hintBox.textContent = `Підказка: ${{q.target.quizHint}} (Походження: ${{q.target.origin}})`;
            hintBox.classList.add('visible');
            document.getElementById('hintBtn').disabled = true;
            document.getElementById('hintBtn').style.opacity = '0.5';
        }}

        function submitQuizAnswer(chosenId) {{
            if (quizState.answered) return;
            quizState.answered = true;
            const q = quizState.questions[quizState.index];
            const isCorrect = chosenId === q.target.id;

            quizState.encountered.push(q.target);
            markDiscovered(q.target.id);

            if (isCorrect) {{
                quizState.score++;
                quizState.streak = quizState.usedHint ? Math.max(1, quizState.streak) : quizState.streak + 1;
                quizState.maxStreak = Math.max(quizState.maxStreak, quizState.streak);
            }} else {{
                quizState.streak = 0;
            }}

            document.getElementById('quizScorePill').textContent = `Очки: ${{quizState.score}}`;
            document.getElementById('quizStreakPill').textContent = `Серія ×${{quizState.streak}}`;

            document.querySelectorAll('#quizOptions .quiz-option').forEach(btn => {{
                btn.disabled = true;
                if (btn.dataset.id === q.target.id) btn.classList.add('correct');
                else if (btn.dataset.id === chosenId && !isCorrect) btn.classList.add('wrong');
            }});

            const stamp = document.getElementById('feedbackStamp');
            stamp.textContent = isCorrect ? 'ТОЧНО В ЦІЛЬ!' : `ЦЕ — ${{q.target.title.toUpperCase()}}`;
            stamp.className = `stamp ${{isCorrect ? 'win' : 'miss'}}`;

            document.getElementById('feedbackOriginPill').textContent = q.target.origin;
            document.getElementById('feedbackStory').textContent = `${{q.target.summary}} ${{q.target.history}}`;
            const fbImg = document.getElementById('feedbackPortrait');
            if (q.target.image) {{
                fbImg.src = q.target.image;
                fbImg.alt = q.target.title;
                fbImg.classList.add('visible');
            }} else {{
                fbImg.classList.remove('visible');
                fbImg.removeAttribute('src');
            }}

            document.getElementById('openSolvedDossierBtn').onclick = () => openEmotionById(q.target.id);
            const isLast = quizState.index >= quizState.questions.length - 1;
            document.getElementById('nextQuestionBtn').textContent = isLast ? 'Отримати квиток спостерігача →' : 'Наступне питання →';

            document.getElementById('quizFeedback').classList.add('visible');
        }}

        function nextQuizQuestion() {{
            if (quizState.index < quizState.questions.length - 1) {{
                quizState.index++;
                renderQuizQuestion();
            }} else {{
                showQuizSummary();
            }}
        }}

        function showQuizSummary() {{
            document.getElementById('quizPlayArea').style.display = 'none';
            document.getElementById('quizResultArea').style.display = 'block';

            const total = quizState.questions.length;
            const ratio = quizState.score / Math.max(1, total);
            let rank = 'Новачок хмар';
            if (ratio >= 0.85) rank = 'Джон Констебл емоцій';
            else if (ratio >= 0.65) rank = 'Антрополог почуттів';
            else if (ratio >= 0.4) rank = 'Польовий дослідник';

            document.getElementById('ticketRank').textContent = rank;
            document.getElementById('ticketScore').textContent = `Результат: ${{quizState.score}} / ${{total}}`;
            document.getElementById('ticketMaxStreak').textContent = `Найкраща серія: ×${{quizState.maxStreak}}`;
            document.getElementById('ticketTotalCollection').textContent = `Колекція: ${{discoveredSet.size}} / ${{EMOTIONS.length}}`;

            const list = document.getElementById('ticketCaughtList');
            list.innerHTML = '';
            quizState.encountered.forEach(emo => {{
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'caught-chip';
                btn.textContent = emo.title;
                btn.onclick = () => openEmotionById(emo.id);
                list.appendChild(btn);
            }});
        }}

        /* ================= MODE 2: COMPASS ================= */
        let compassMatches = [];
        let compassIdx = 0;

        function updateCompass(resetIndex = true) {{
            const focus = document.getElementById('compassFocus').value;
            const weather = document.getElementById('compassWeather').value;
            const impulse = document.getElementById('compassImpulse').value;

            document.getElementById('compassBoard').dataset.weather = weather;

            // Score every emotion by fit, preferring rich / cultural / nuanced matches
            const scored = EMOTIONS.map(e => {{
                let score = 0;
                if (e.compass && e.compass.weather === weather) score += 5;
                if (e.compass && Array.isArray(e.compass.focus) && e.compass.focus.includes(focus)) score += 4;
                if (e.compass && Array.isArray(e.compass.impulse) && e.compass.impulse.includes(impulse)) score += 3;
                if (e.isCultural) score += 1.2; // subtly favor memorable book discoveries
                return {{ emo: e, score }};
            }}).sort((a, b) => b.score - a.score);

            const topScore = scored[0] ? scored[0].score : 0;
            compassMatches = scored.filter(x => x.score >= Math.max(5, topScore - 2.5)).map(x => x.emo);
            if (compassMatches.length < 3) compassMatches = scored.slice(0, 6).map(x => x.emo);
            if (resetIndex) compassIdx = 0;

            renderCompassResult();
        }}

        function cycleCompassMatch() {{
            if (!compassMatches.length) return;
            compassIdx = (compassIdx + 1) % compassMatches.length;
            renderCompassResult();
        }}

        function renderCompassResult() {{
            const emo = compassMatches[compassIdx];
            if (!emo) return;

            document.getElementById('compassTitle').textContent = emo.title;
            const cImg = document.getElementById('compassPortrait');
            if (emo.image) {{
                cImg.src = emo.image;
                cImg.alt = emo.title;
                cImg.classList.add('visible');
            }} else {{
                cImg.classList.remove('visible');
                cImg.removeAttribute('src');
            }}
            document.getElementById('compassOrigin').textContent = emo.origin;
            document.getElementById('compassValence').textContent = emo.valenceLabel;
            document.getElementById('compassSummary').textContent = emo.summary;
            document.getElementById('compassManifest').textContent = emo.manifestation;
            document.getElementById('compassOpenDossierBtn').onclick = () => openEmotionById(emo.id);

            const neighborsWrap = document.getElementById('compassNeighbors');
            neighborsWrap.innerHTML = '<span class="compass-neighbors-label">Сусідні відтінки:</span>';
            const neighbors = compassMatches.filter(x => x.id !== emo.id).slice(0, 3);
            neighbors.forEach(n => {{
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'caught-chip';
                btn.textContent = n.title;
                btn.onclick = () => openEmotionById(n.id);
                neighborsWrap.appendChild(btn);
            }});
        }}

        /* ================= VIRTUALIZED HERO 3D FACE CAROUSEL ================= */
        const CAROUSEL_SLIDES = {carousel_slides_json};
        const CAROUSEL_IMAGE_MAP = Object.fromEntries(CAROUSEL_SLIDES.map(s => [s.id, s.img]));
        let carouselIndex = 0;
        let carouselBufferIsA = true;
        let carouselTimer = null;
        let carouselPaused = false;
        let touchStartX = null;

        function renderCarousel(instant = false) {{
            const slide = CAROUSEL_SLIDES[carouselIndex];
            if (!slide) return;

            const imgA = document.getElementById('carouselImgA');
            const imgB = document.getElementById('carouselImgB');
            if (instant) {{
                imgA.src = slide.img;
                imgA.alt = `${{slide.title}} — 3D портрет емоції`;
                imgA.classList.add('active');
                imgB.classList.remove('active');
                carouselBufferIsA = true;
            }} else {{
                const nextImg = carouselBufferIsA ? imgB : imgA;
                const prevImg = carouselBufferIsA ? imgA : imgB;
                nextImg.src = slide.img;
                nextImg.alt = `${{slide.title}} — 3D портрет емоції`;
                nextImg.classList.add('active');
                prevImg.classList.remove('active');
                carouselBufferIsA = !carouselBufferIsA;
            }}

            // Preload next portrait smoothly
            const upcoming = CAROUSEL_SLIDES[(carouselIndex + 1) % CAROUSEL_SLIDES.length];
            if (upcoming) {{
                const pre = new Image();
                pre.src = upcoming.img;
            }}

            const total = CAROUSEL_SLIDES.length;
            const pad = total >= 100 ? 3 : 2;
            document.getElementById('carouselCounter').textContent =
                `${{String(carouselIndex + 1).padStart(pad, '0')}} / ${{String(total).padStart(pad, '0')}}`;
            document.getElementById('carouselTitle').textContent = slide.title;
            document.getElementById('carouselCaption').textContent = slide.summary;
            document.getElementById('carouselOrigin').textContent = slide.origin;
            const bar = document.getElementById('carouselProgressBar');
            if (bar) bar.style.width = `${{Math.round(((carouselIndex + 1) / total) * 100)}}%`;
        }}

        function goToCarouselSlide(idx) {{
            carouselIndex = ((idx % CAROUSEL_SLIDES.length) + CAROUSEL_SLIDES.length) % CAROUSEL_SLIDES.length;
            renderCarousel(false);
            restartCarouselTimer();
        }}

        function stepCarousel(delta) {{
            goToCarouselSlide(carouselIndex + delta);
        }}

        function shuffleCarousel() {{
            if (CAROUSEL_SLIDES.length < 2) return;
            let next = carouselIndex;
            while (next === carouselIndex) {{
                next = Math.floor(Math.random() * CAROUSEL_SLIDES.length);
            }}
            goToCarouselSlide(next);
        }}

        function openActiveCarouselEmotion() {{
            const slide = CAROUSEL_SLIDES[carouselIndex];
            if (slide) openEmotionById(slide.id);
        }}

        function restartCarouselTimer() {{
            if (carouselTimer) clearInterval(carouselTimer);
            const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
            if (reduceMotion) return;
            carouselTimer = setInterval(() => {{
                if (!carouselPaused && !currentModalId) {{
                    carouselIndex = (carouselIndex + 1) % CAROUSEL_SLIDES.length;
                    renderCarousel(false);
                }}
            }}, 4200);
        }}

        const heroCarouselEl = document.getElementById('heroCarousel');
        if (heroCarouselEl) {{
            heroCarouselEl.addEventListener('mouseenter', () => {{ carouselPaused = true; }});
            heroCarouselEl.addEventListener('mouseleave', () => {{ carouselPaused = false; }});
            heroCarouselEl.addEventListener('focusin', () => {{ carouselPaused = true; }});
            heroCarouselEl.addEventListener('focusout', () => {{ carouselPaused = false; }});
            heroCarouselEl.addEventListener('touchstart', (e) => {{
                if (e.touches && e.touches.length) touchStartX = e.touches[0].clientX;
            }}, {{ passive: true }});
            heroCarouselEl.addEventListener('touchend', (e) => {{
                if (touchStartX === null || !e.changedTouches || !e.changedTouches.length) return;
                const dx = e.changedTouches[0].clientX - touchStartX;
                if (Math.abs(dx) > 40) stepCarousel(dx < 0 ? 1 : -1);
                touchStartX = null;
            }}, {{ passive: true }});
        }}

        /* ================= SCROLL TO TOP ================= */
        function scrollToTop() {{
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}

        window.addEventListener('scroll', () => {{
            const btn = document.getElementById('scrollTopBtn');
            btn.classList.toggle('visible', window.scrollY > 360);
        }});

        // Initial hydration
        syncDiscoveredUI();
        updateCompass(true);
        renderCarousel(true);
        restartCarouselTimer();
    </script>
</body>
</html>
'''

    out_html = os.path.join(BASE_DIR, "index.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated {out_html}")


if __name__ == "__main__":
    build_site()

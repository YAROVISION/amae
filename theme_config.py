import json

# Shared 12 color themes (8 light + 4 dark) used across all pages of Amae
COLOR_THEMES = [
    {
        "name": "Ботаніка",
        "colors": ["#1F665A", "#CDC6C3", "#C35036", "#ABA56E", "#5F5A10"],
        "pageBg": "#faf8f6",
    },
    {
        "name": "Неон Поп",
        "colors": ["#2438E8", "#F1EEFC", "#FF6B4A", "#C9F25A", "#2F5D50"],
        "pageBg": "#ffffff",
    },
    {
        "name": "Теплий папір",
        "colors": ["#486789", "#E6E2CF", "#BC4129", "#D9C89E", "#42623E"],
        "pageBg": "#f0eddf",
    },
    {
        "name": "Кава й бурштин",
        "colors": ["#65483D", "#9E8279", "#BC2041", "#FDBF6E", "#564C55"],
        "pageBg": "#faf7f5",
    },
    {
        "name": "Пилова троянда",
        "colors": ["#3A362E", "#DDCACE", "#D45F5F", "#E9A098", "#7C7B6F"],
        "pageBg": "#fbf8f9",
    },
    {
        "name": "Лісовий сад",
        "colors": ["#014022", "#84B09F", "#E45545", "#C98F70", "#6D972E"],
        "pageBg": "#f6faf8",
    },
    {
        "name": "Морський бриз",
        "colors": ["#1B78AF", "#DFE1E0", "#D28782", "#EBC678", "#B4C6D0"],
        "pageBg": "#f7f9fa",
    },
    {
        "name": "Коріння й гранат",
        "colors": ["#3C3229", "#6A5C54", "#E7242D", "#FC5F6A", "#733722"],
        "pageBg": "#faf6f5",
    },
    {
        "name": "Нічний сад",
        "colors": ["#798F60", "#B4AFAC", "#BB4E58", "#B7C397", "#873A46"],
        "pageBg": "#171516",
        "dark": True,
    },
    {
        "name": "Хвойний гранат",
        "colors": ["#6c0503", "#828c84", "#d02a2a", "#9f7453", "#1e2625"],
        "pageBg": "#1e2625",
        "dark": True,
    },
    {
        "name": "Махагоні",
        "colors": ["#5a381b", "#818181", "#a0302d", "#c09669", "#3b1615"],
        "pageBg": "#3b1615",
        "dark": True,
    },
    {
        "name": "Кедр і мідь",
        "colors": ["#4F4B40", "#D2A16E", "#B55E28", "#3F2512", "#232E20"],
        "pageBg": "#232E20",
        "dark": True,
    },
]


def color_themes_js() -> str:
    return json.dumps(COLOR_THEMES, ensure_ascii=False)

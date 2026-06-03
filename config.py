import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tht_session.json")

DEFAULT_CONFIG = {
    "user_name": None,
    "ai_name": None,
    "gender": None,
    "language": "TR",
    "api_key": None,
    "first_run": True
}

LANGUAGES = {
    "TR": "Türkçe",
    "EN": "English",
    "RU": "Русский",
    "DE": "Deutsch",
    "FR": "Français",
    "AR": "العربية",
    "AZ": "Azərbaycan",
    "KZ": "Қазақша",
    "UK": "Українська",
    "ES": "Español",
    "ZH": "中文",
    "JA": "日本語",
    "KO": "한국어",
    "PT": "Português",
    "IT": "Italiano",
    "PL": "Polski",
    "NL": "Nederlands",
    "FA": "فارسی",
    "HI": "हिन्दी",
    "SW": "Kiswahili",
}

COUNTRY_WARNINGS = {
    "TR": (
        "YASAL UYARI — TÜRKİYE CUMHURİYETİ\n"
        "TCK Madde 243 — Bilişim sistemine girme: 1-3 yıl hapis\n"
        "TCK Madde 244 — Sistemi engelleme, bozma, verileri yok etme: 1-5 yıl hapis\n"
        "TCK Madde 245 — Banka/kredi kartı bilgilerini ele geçirme: 3-7 yıl hapis\n"
        "Bu araç YALNIZCA eğitim ve meşru güvenlik araştırmaları içindir.\n"
        "İzinsiz sistemlere erişim SUÇTUR ve yasal yaptırıma tabidir.\n"
        "Geliştirici hiçbir kötüye kullanımdan sorumlu tutulamaz."
    ),
    "EN": (
        "LEGAL WARNING — INTERNATIONAL\n"
        "Computer Fraud and Abuse Act (CFAA) — Unauthorized access is a federal crime.\n"
        "This tool is ONLY for educational and legitimate security research purposes.\n"
        "Unauthorized access to systems is ILLEGAL and subject to criminal prosecution.\n"
        "The developer bears NO responsibility for any misuse."
    ),
    "DE": (
        "RECHTLICHER HINWEIS — DEUTSCHLAND\n"
        "§202a StGB — Ausspähen von Daten: bis zu 3 Jahre Freiheitsstrafe\n"
        "Dieses Tool dient ausschließlich Bildungs- und Sicherheitsforschungszwecken.\n"
        "Unbefugter Zugriff ist STRAFBAR."
    ),
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                cfg = DEFAULT_CONFIG.copy()
                cfg.update(data)
                return cfg
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def reset_config():
    if os.path.exists(CONFIG_FILE):
        os.remove(CONFIG_FILE)
    return DEFAULT_CONFIG.copy()

def get_api_key(cfg):
    if cfg.get("api_key"):
        return cfg["api_key"]
    return os.environ.get("ANTHROPIC_API_KEY", "")

def get_country_warning(lang):
    return COUNTRY_WARNINGS.get(lang, COUNTRY_WARNINGS["EN"])

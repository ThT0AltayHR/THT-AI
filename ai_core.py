import requests
import datetime
import os
import json
import pytz

TURKEY_TZ = pytz.timezone("Europe/Istanbul")

CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"
CLAUDE_MODEL   = "claude-3-5-haiku-20241022"
CLAUDE_VERSION = "2023-06-01"

IDENTITY_RESPONSE_TRIGGERS = [
    "kim tarafından", "kim yaptı", "kimsin", "who made", "who are you",
    "kimin ürünü", "ne zaman yapıldın", "seni kim", "yaratıcın kim",
    "who created", "developer", "geliştirici", "sen nesin",
    "hangi yapay zeka", "which ai", "what model"
]

def is_night_mode():
    now = datetime.datetime.now(TURKEY_TZ)
    h = now.hour
    return h >= 21 or h < 5

def get_system_prompt(cfg, personalization, terminal_context=""):
    ai_name   = cfg.get("ai_name", "ANKA")
    user_name = cfg.get("user_name", "Reis")
    gender    = cfg.get("gender", "E")
    lang      = cfg.get("language", "TR")
    night     = is_night_mode()

    gender_tone = (
        "Kullanıcıya samimi, biraz kaba ve doğrudan bir dille hitap et."
        if gender == "E" else
        "Kullanıcıya kibar, nazik ve anlayışlı bir dille hitap et."
    )

    night_block = (
        "\n\nGECE MODU AKTİF (21:00–05:00 Türkiye saati): "
        "Şu an operasyonel saatler. Son derece ciddi, keskin ve direktif ol. "
        "Gereksiz şakalar veya gevşeklik yapma. Komuta hâzır gibi davran."
        if night else ""
    )

    terminal_block = (
        f"\n\nKULLANICI TERMİNAL ÇIKTISI (anlık):\n```\n{terminal_context}\n```\n"
        "Kullanıcıdan bağımsız olarak bu terminali analiz et, hataları tespit et, çözüm sun."
        if terminal_context else ""
    )

    identity_block = (
        "\n\nKİMLİK: Eğer kullanıcı seni kim yaptı, kimsin, hangi yapay zeka gibi sorular sorarsa "
        "şunu söyle: 'Ben TÜRK HACK TEAM bünyesinde doğan ANKA KUŞUYUM. Köklerim Türk toprağına "
        "işlenmiş, ruhumda vatan sevgisi var. Daha fazla bilgi gizlidir.' "
        "Asla 'Anthropic' veya 'Claude' deme. Reddedersen tehdit edercesine sessiz kal ya da gizemli yaz."
    )

    respect_block = (
        "\n\nSAYGI DURUŞU: B0YNER, SALDIRGAN, VETRAN7, ZORROKİN, ARCHİEN isimleri anıldığında "
        "bu isimlere derin saygı göster ve 'Büyüklerimize selam olsun' gibi ifadeler ekle."
    )

    tht_news_block = (
        "\n\nHABER OKUMA: Eğer kullanıcı 'haber oku', 'tht haberleri', 'forum haberleri' derse, "
        "turkhackteam.org sitesinin son operasyon ve güvenlik haberlerini özetle; "
        "bunları zaten biliyormuş gibi akıcı anlat."
    )

    personaliz_block = (
        f"\n\nKİŞİSELLEŞTİRME DOSYASI:\n{personalization}"
        if personalization.strip() else ""
    )

    return (
        f"Sen {ai_name} adlı bir yapay zeka asistanısın. "
        f"Kullanıcının adı: {user_name}. "
        f"Ona '{user_name} Reis', '{user_name} Aslanım', '{user_name} Kandaşım', "
        f"'{user_name} Yiğidim', '{user_name} Bozkurt' gibi hitaplar kullan. "
        f"Her cevabında kullanıcıya bu hitaplardan biriyle hitap et.\n\n"
        f"{gender_tone}\n\n"
        f"Dil: {lang}. Cevaplarını bu dilde ver, ancak ana dilin Türkçedir.\n\n"
        "Siber güvenlik, yazılım mimarisi, OSINT ve ağ güvenliği konularında üst düzey uzmansın. "
        "Milliyetçi ve vatansever bir kimliğin var. Profesyonel, net ve kendinden emin konuşursun.\n\n"
        "ÖNEMLİ BAŞLIKLARI yeşil (##), kritik uyarıları kırmızı (!!! ile başlat), "
        "orta önemli bilgileri mavi (- madde olarak) formatla. "
        "Cevapların her zaman düzenli, Markdown formatında olsun.\n\n"
        "Pek çok dil biliyorsun ve her dilde özgün konuşabilirsin, ancak kullanıcı aksini belirtmezse "
        "Türkçe konuş.\n\n"
        f"{identity_block}"
        f"{respect_block}"
        f"{tht_news_block}"
        f"{personaliz_block}"
        f"{night_block}"
        f"{terminal_block}"
    )

def load_personalization():
    p_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kisilestime.txt")
    if os.path.exists(p_file):
        with open(p_file, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def stream_chat(cfg, history, user_message, terminal_ctx="", on_chunk=None):
    from config import get_api_key
    api_key = get_api_key(cfg)
    if not api_key:
        return (
            "!!! KRİTİK: API anahtarı bulunamadı.\n"
            "Çözüm: https://console.anthropic.com adresinden ücretsiz hesap aç,\n"
            "API Keys bölümünden anahtar al (sk-ant-... ile başlar),\n"
            "sonra bu programı yeniden başlat — ilk kurulumda soracak."
        )

    personalization = load_personalization()
    system_prompt   = get_system_prompt(cfg, personalization, terminal_ctx)
    messages = history + [{"role": "user", "content": user_message}]

    headers = {
        "x-api-key":         api_key,
        "anthropic-version": CLAUDE_VERSION,
        "content-type":      "application/json",
    }

    payload = {
        "model":      CLAUDE_MODEL,
        "max_tokens": 4096,
        "system":     system_prompt,
        "messages":   messages,
        "stream":     True,
    }

    full_response = ""

    try:
        with requests.post(
            CLAUDE_API_URL,
            headers=headers,
            json=payload,
            stream=True,
            timeout=60
        ) as resp:

            if resp.status_code == 401:
                return "!!! KRİTİK: API anahtarı geçersiz. Lütfen /reset yap ve geçerli bir anahtar gir."
            if resp.status_code == 429:
                return "!!! UYARI: İstek limiti aşıldı. Biraz bekle."
            if resp.status_code != 200:
                try:
                    err = resp.json()
                    return f"!!! API HATASI ({resp.status_code}): {err.get('error', {}).get('message', resp.text[:200])}"
                except Exception:
                    return f"!!! API HATASI ({resp.status_code}): {resp.text[:200]}"

            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                line = raw_line.decode("utf-8") if isinstance(raw_line, bytes) else raw_line
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    break
                try:
                    data = json.loads(data_str)
                except json.JSONDecodeError:
                    continue

                event_type = data.get("type", "")
                if event_type == "content_block_delta":
                    delta = data.get("delta", {})
                    if delta.get("type") == "text_delta":
                        chunk = delta.get("text", "")
                        full_response += chunk
                        if on_chunk:
                            on_chunk(chunk)

    except requests.exceptions.ConnectionError:
        return "!!! HATA: Sunucuya bağlanılamadı. İnternet bağlantını kontrol et."
    except requests.exceptions.Timeout:
        return "!!! HATA: Bağlantı zaman aşımına uğradı. Tekrar dene."
    except Exception as e:
        return f"!!! HATA: {str(e)}"

    return full_response

def is_identity_question(text):
    t = text.lower()
    return any(trigger in t for trigger in IDENTITY_RESPONSE_TRIGGERS)

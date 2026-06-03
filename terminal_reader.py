import subprocess
import os
import sys
import re

TERMINAL_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terminal_log.txt")

def get_terminal_output(lines=80):
    output_parts = []

    if os.path.exists(TERMINAL_LOG):
        try:
            with open(TERMINAL_LOG, "r", encoding="utf-8", errors="ignore") as f:
                content = f.readlines()
                last_lines = content[-lines:]
                output_parts.append("".join(last_lines))
        except Exception:
            pass

    if not output_parts:
        try:
            result = subprocess.run(
                ["script", "-q", "-c", "history 50", "/dev/null"],
                capture_output=True, text=True, timeout=3
            )
            if result.stdout:
                output_parts.append(result.stdout)
        except Exception:
            pass

    if not output_parts:
        try:
            shell = os.environ.get("SHELL", "bash")
            hist_file = os.path.expanduser("~/.bash_history")
            if "zsh" in shell:
                hist_file = os.path.expanduser("~/.zsh_history")
            if os.path.exists(hist_file):
                with open(hist_file, "r", encoding="utf-8", errors="ignore") as f:
                    lines_data = f.readlines()
                    output_parts.append("Son Komutlar:\n" + "".join(lines_data[-30:]))
        except Exception:
            pass

    return "\n".join(output_parts).strip() if output_parts else ""

def fetch_url_content(url, timeout=10):
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", "--max-time", str(timeout),
             "--user-agent", "Mozilla/5.0 (compatible; THT-AI/1.0)",
             url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return result.stdout if result.returncode == 0 else ""
    except Exception:
        try:
            import requests
            r = requests.get(url, timeout=timeout, headers={
                "User-Agent": "Mozilla/5.0 (compatible; THT-AI/1.0)"
            })
            return r.text
        except Exception:
            return ""

def strip_html(html):
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        return "\n".join(lines[:120])
    except Exception:
        clean = re.sub(r"<[^>]+>", " ", html)
        clean = re.sub(r"\s+", " ", clean)
        return clean[:3000]

def fetch_tht_news():
    html = fetch_url_content("https://www.turkhackteam.org", timeout=12)
    if not html:
        return "Bağlantı kurulamadı. İnternet bağlantısını kontrol edin."
    text = strip_html(html)
    return text if text else "İçerik alınamadı."

def fetch_osint_ip(ip):
    url = f"https://ipapi.co/{ip}/json/"
    try:
        import requests
        r = requests.get(url, timeout=8)
        data = r.json()
        return (
            f"IP: {data.get('ip', ip)}\n"
            f"Ülke: {data.get('country_name', '?')}\n"
            f"Şehir: {data.get('city', '?')}\n"
            f"Bölge: {data.get('region', '?')}\n"
            f"ISP/Org: {data.get('org', '?')}\n"
            f"ASN: {data.get('asn', '?')}\n"
            f"Zaman Dilimi: {data.get('timezone', '?')}\n"
            f"Enlem/Boylam: {data.get('latitude', '?')}, {data.get('longitude', '?')}"
        )
    except Exception as e:
        return f"IP sorgusu başarısız: {e}"

def check_port(host, port, timeout=3):
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((host, int(port)))
        s.close()
        return result == 0
    except Exception:
        return False

def whois_lookup(domain):
    try:
        result = subprocess.run(
            ["whois", domain],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0 and result.stdout:
            lines = [l for l in result.stdout.splitlines() if l.strip() and not l.startswith("%")]
            return "\n".join(lines[:40])
        return "Whois verisi alınamadı."
    except FileNotFoundError:
        return "Whois komutu bulunamadı. Termux'ta: pkg install whois"
    except Exception as e:
        return f"Whois hatası: {e}"

def dns_lookup(domain):
    try:
        result = subprocess.run(
            ["nslookup", domain],
            capture_output=True, text=True, timeout=8
        )
        return result.stdout if result.stdout else "DNS bilgisi alınamadı."
    except FileNotFoundError:
        try:
            result = subprocess.run(
                ["host", domain],
                capture_output=True, text=True, timeout=8
            )
            return result.stdout if result.stdout else "DNS bilgisi alınamadı."
        except Exception:
            return "DNS sorgu aracı bulunamadı."
    except Exception as e:
        return f"DNS hatası: {e}"

def detect_at_mention(text, ai_name):
    pattern = rf"@{re.escape(ai_name)}\s*(.*)"
    m = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    if m:
        return m.group(1).strip()
    return None

def log_to_file(text):
    try:
        with open(TERMINAL_LOG, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception:
        pass

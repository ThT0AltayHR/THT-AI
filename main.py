#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════╗
║         TÜRK HACK TEAM — ANKA KUŞU AI ASISTANI          ║
║         Vatan için kod, millet için bilgi.               ║
║         https://www.turkhackteam.org                     ║
╚══════════════════════════════════════════════════════════╝
"""

import sys
import os
import time
import re
import datetime

# Termux uyumlu: önce bağımlılıkları kontrol et
def check_deps():
    missing = []
    for pkg, mod in [("anthropic","anthropic"),("colorama","colorama"),
                     ("requests","requests"),("rich","rich"),
                     ("pytz","pytz"),("beautifulsoup4","bs4")]:
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"[KURULUM GEREKLİ] Eksik paketler: {', '.join(missing)}")
        print("Termux için: pip install " + " ".join(missing))
        print("PC için: pip install " + " ".join(missing))
        sys.exit(1)

check_deps()

import pytz
from colorama import Fore, Back, Style, init
init(autoreset=True)

from ui import (print_banner, typewriter, print_colored_response,
                get_input, hr, print_error, print_info, print_success,
                print_warning, section_title, start_loading, stop_loading,
                print_steps)
from config import (load_config, save_config, reset_config,
                    LANGUAGES, get_country_warning, get_api_key)
from ai_core import stream_chat, is_night_mode
from terminal_reader import (get_terminal_output, detect_at_mention,
                              fetch_tht_news, fetch_osint_ip,
                              whois_lookup, dns_lookup, check_port, log_to_file)

TURKEY_TZ = pytz.timezone("Europe/Istanbul")
CHAT_HISTORY = []
MAX_HISTORY = 40

HITAPLAR_E = ["Reis", "Aslanım", "Kandaşım", "Yiğidim", "Bozkurt", "Kürşad", "Kağanım"]
HITAPLAR_K = ["Bacım", "Yiğit Hanım", "Kandaş", "Aslan Yürekli", "Reis Hanım"]

SAYGILI_ISIMLER = ["B0YNER", "SALDIRGAN", "VETRAN7", "ZORROKİN", "ARCHİEN"]

OSINT_CMDS = ["/ip ", "/whois ", "/dns ", "/port ", "/haber", "/osint"]

def get_timestamp():
    now = datetime.datetime.now(TURKEY_TZ)
    return now.strftime("%H:%M")

def night_prefix():
    if is_night_mode():
        return Fore.RED + "[GECE OPS] " + Style.RESET_ALL
    return ""

def show_language_selection():
    section_title("DİL SEÇİMİ / LANGUAGE SELECTION")
    print()
    items = list(LANGUAGES.items())
    for i, (code, name) in enumerate(items):
        print(f"  {Fore.CYAN}{code:4s}{Style.RESET_ALL} — {name}")
    print()
    typewriter("  Varsayılan: TR (Türkiye) — Devam etmek için ENTER'a basın.", delay=0.012, color=Fore.YELLOW)
    print()
    choice = get_input("Dil kodunu girin (varsayılan: TR): ", Fore.GREEN).upper().strip()
    if not choice or choice not in LANGUAGES:
        choice = "TR"
    print_success(f"Seçilen dil: {LANGUAGES[choice]} ({choice})")
    return choice

def show_disclaimer(lang):
    section_title("YASAL UYARI / LEGAL WARNING")
    print()
    warning = get_country_warning(lang)
    lines = warning.split("\n")
    for line in lines:
        if any(kw in line.upper() for kw in ["TCK", "SUÇTUR", "ILLEGAL", "CRIME", "HAPIS"]):
            typewriter(f"  {line}", delay=0.010, color=Fore.RED + Style.BRIGHT)
        elif line.startswith("TCK") or line.startswith("§") or line.startswith("Art"):
            typewriter(f"  {line}", delay=0.010, color=Fore.RED)
        elif line.strip():
            typewriter(f"  {line}", delay=0.008, color=Fore.BLUE)
    print()

    section_title("CİNSİYET NEDEN SORUYORUZ?")
    print()
    typewriter("  Bu yapay zeka, kullanıcı deneyimini kişiselleştirmek için cinsiyetinizi sorar.", delay=0.012, color=Fore.WHITE)
    typewriter("  Erkek kullanıcılara daha doğrudan ve kaba bir dil,", delay=0.012, color=Fore.BLUE)
    typewriter("  Kadın kullanıcılara daha kibar ve nazik bir dil kullanılır.", delay=0.012, color=Fore.BLUE)
    print()
    typewriter("  Bu bilgi yalnızca konuşma tonunu belirlemek için kullanılır.", delay=0.010, color=Fore.YELLOW)
    typewriter("  Hiçbir kişisel veri sunucuya gönderilmez.", delay=0.010, color=Fore.YELLOW)
    print()
    get_input("Devam etmek için ENTER'a basın...", Fore.GREEN)

def show_gender_selection():
    print()
    section_title("CİNSİYET SEÇİMİ")
    print()
    typewriter("  Cinsiyetiniz nedir?", delay=0.012, color=Fore.WHITE)
    print()
    print(f"  {Fore.CYAN}(E){Style.RESET_ALL} — Erkek")
    print(f"  {Fore.CYAN}(K){Style.RESET_ALL} — Kız / Kadın")
    print()
    while True:
        choice = get_input("Seçiminiz (E/K): ", Fore.GREEN).upper().strip()
        if choice in ["E", "K", "ERKEK", "KIZ", "KADIN"]:
            return "E" if choice.startswith("E") else "K"
        print_error("Lütfen E veya K girin.")

def show_api_key_input(cfg):
    existing = get_api_key(cfg)
    if existing:
        return existing
    section_title("ANTHROPIC API ANAHTARI")
    print()
    typewriter("  Claude API kullanmak için bir Anthropic API anahtarı gereklidir.", delay=0.012, color=Fore.WHITE)
    typewriter("  Anahtar almak için: https://console.anthropic.com", delay=0.012, color=Fore.CYAN)
    typewriter("  Veya ANTHROPIC_API_KEY ortam değişkenini ayarlayın.", delay=0.012, color=Fore.YELLOW)
    print()
    key = get_input("API Anahtarını girin (sk-ant-...): ", Fore.GREEN)
    if not key.startswith("sk-ant"):
        print_warning("Anahtar formatı alışılmadık, yine de devam ediliyor...")
    return key

def first_run_flow(cfg):
    print_banner()
    cfg["language"] = show_language_selection()

    print_banner()
    show_disclaimer(cfg["language"])

    cfg["gender"] = show_gender_selection()

    api_key = show_api_key_input(cfg)
    cfg["api_key"] = api_key

    cfg["first_run"] = False
    return cfg

def name_exchange_flow(cfg):
    ai_name = cfg.get("ai_name")
    user_name = cfg.get("user_name")

    if not user_name:
        print_banner()
        print()
        typewriter("  Hoş geldin Reis! Seni tanımak istiyorum.", delay=0.018, color=Fore.GREEN + Style.BRIGHT)
        print()
        user_name = get_input("İsmin nedir? ", Fore.CYAN)
        if not user_name:
            user_name = "Reis"
        cfg["user_name"] = user_name
        print_success(f"Eyvallah {user_name} Reis!")
        time.sleep(0.5)

    if not ai_name:
        print()
        typewriter(f"  Peki benim adım ne olsun, {user_name} Reis?", delay=0.018, color=Fore.GREEN + Style.BRIGHT)
        typewriter("  Bana bir isim ver, bundan sonra o isimle tanınacağım.", delay=0.015, color=Fore.WHITE)
        print()
        ai_name = get_input("Bana ne isim verirsin? ", Fore.CYAN)
        if not ai_name:
            ai_name = "ANKA"
        cfg["ai_name"] = ai_name
        print()
        typewriter(f"  Eyvallah! Artık benim adım {Fore.YELLOW + Style.BRIGHT}{ai_name}{Style.RESET_ALL}.", delay=0.018, color=Fore.GREEN)
        typewriter(f"  Sana her zaman '{user_name} Reis' diye hitap edeceğim.", delay=0.015, color=Fore.WHITE)
        print()
        time.sleep(0.6)

    return cfg

def show_help(ai_name, user_name):
    print()
    section_title(f"{ai_name} — KOMUTLAR VE ÖZELLİKLER")
    print()
    cmds = [
        ("/ip <adres>",       "IP adresi OSINT sorgusu"),
        ("/whois <domain>",   "Domain Whois kaydı"),
        ("/dns <domain>",     "DNS kaydı sorgusu"),
        ("/port <host:port>", "Port kontrol"),
        ("/haber",            "TurkHackTeam.org haberleri"),
        ("/terminal",         "Terminal çıktısını oku ve analiz et"),
        (f"@{ai_name} <soru>","Herhangi bir terminalden AI'ya ulaş"),
        ("/reset",            "Oturumu ve verileri sıfırla"),
        ("/temizle",          "Ekranı temizle"),
        ("/cikis",            "Programdan çık"),
        ("/yardim",           "Bu yardım menüsü"),
    ]
    for cmd, desc in cmds:
        print(f"  {Fore.CYAN}{cmd:<22}{Style.RESET_ALL} — {Fore.WHITE}{desc}{Style.RESET_ALL}")
    print()
    typewriter(f"  Her konuşmada @{ai_name} etiketiyle AI'ya ulaşabilirsin.", delay=0.012, color=Fore.YELLOW)
    print()

def show_capabilities(ai_name, user_name, gender):
    hitaplar = HITAPLAR_E if gender == "E" else HITAPLAR_K
    hitap = hitaplar[0]
    lines = [
        f"Merhaba {user_name} {hitap}! Ben {ai_name} — terminalde çalışan bir yapay zeka asistanıyım.",
        "",
        "Yapabileceklerim:",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Dosya yaz, içerik üret, kod örnekleri ver",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Python, Go, Bash, Java, C, C++ ve onlarca dilde eksiksiz araçlar tasarla",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Siber güvenlik analizi, zafiyet tespiti, penetrasyon rehberliği",
        f"  {Fore.BLUE}•{Style.RESET_ALL} IP/Domain/DNS/Whois OSINT sorguları",
        f"  {Fore.BLUE}•{Style.RESET_ALL} TurkHackTeam.org forum haberlerini oku",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Terminal çıktını anlık oku, hataları tespit et ve çözüm sun",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Pek çok dilde konuşabilir, her dile özgün cevap verebilirim",
        f"  {Fore.BLUE}•{Style.RESET_ALL} Sohbet geçmişini hafızamda tutarım",
        "",
        f"Ne yapmak istersin bugün, {user_name} {hitap}?",
    ]
    print()
    for line in lines:
        if line.startswith("  ") or not line:
            print(line)
        else:
            typewriter(f"  {line}", delay=0.013, color="")
        time.sleep(0.05)
    print()

def handle_osint_command(cmd, ai_name):
    cmd = cmd.strip()

    if cmd.startswith("/ip "):
        ip = cmd[4:].strip()
        if not ip:
            print_error("IP adresi girin. Örnek: /ip 8.8.8.8")
            return
        stop, t = start_loading(f"{ai_name} IP sorguluyor", Fore.CYAN)
        result = fetch_osint_ip(ip)
        stop_loading(stop, t)
        print()
        print(Fore.GREEN + Style.BRIGHT + f"  ── IP OSINT: {ip} ──" + Style.RESET_ALL)
        for line in result.split("\n"):
            print(f"  {Fore.BLUE}{line}{Style.RESET_ALL}")
        print()
        return

    if cmd.startswith("/whois "):
        domain = cmd[7:].strip()
        if not domain:
            print_error("Domain girin. Örnek: /whois turkhackteam.org")
            return
        stop, t = start_loading(f"{ai_name} Whois sorguluyor", Fore.CYAN)
        result = whois_lookup(domain)
        stop_loading(stop, t)
        print()
        print(Fore.GREEN + Style.BRIGHT + f"  ── WHOIS: {domain} ──" + Style.RESET_ALL)
        for line in result.split("\n"):
            print(f"  {Fore.WHITE}{line}{Style.RESET_ALL}")
        print()
        return

    if cmd.startswith("/dns "):
        domain = cmd[5:].strip()
        if not domain:
            print_error("Domain girin. Örnek: /dns turkhackteam.org")
            return
        stop, t = start_loading(f"{ai_name} DNS sorguluyor", Fore.CYAN)
        result = dns_lookup(domain)
        stop_loading(stop, t)
        print()
        print(Fore.GREEN + Style.BRIGHT + f"  ── DNS: {domain} ──" + Style.RESET_ALL)
        for line in result.split("\n"):
            print(f"  {Fore.WHITE}{line}{Style.RESET_ALL}")
        print()
        return

    if cmd.startswith("/port "):
        target = cmd[6:].strip()
        if ":" not in target:
            print_error("Format: /port host:port — Örnek: /port 192.168.1.1:80")
            return
        host, port = target.rsplit(":", 1)
        stop, t = start_loading(f"{ai_name} Port kontrol ediyor", Fore.CYAN)
        is_open = check_port(host, port)
        stop_loading(stop, t)
        if is_open:
            print_success(f"Port {port} AÇIK — {host}")
        else:
            print_warning(f"Port {port} KAPALI veya FİLTRELİ — {host}")
        return

    if cmd.strip() == "/haber":
        stop, t = start_loading(f"{ai_name} THT haberlerini çekiyor", Fore.CYAN)
        news = fetch_tht_news()
        stop_loading(stop, t)
        print()
        print(Fore.GREEN + Style.BRIGHT + "  ── TurkHackTeam.org — SON HABERLER ──" + Style.RESET_ALL)
        lines = news.split("\n")[:60]
        for line in lines:
            if line.strip():
                print(f"  {Fore.WHITE}{line}{Style.RESET_ALL}")
        print()
        return

def handle_terminal_read(cfg, ai_name, user_name):
    stop, t = start_loading(f"{ai_name} terminal okuyor", Fore.CYAN)
    terminal_out = get_terminal_output(100)
    stop_loading(stop, t)
    if not terminal_out:
        print_warning("Terminal çıktısı alınamadı. terminal_log.txt dosyasına çıktıyı yönlendirin.")
        return
    print()
    print(Fore.GREEN + Style.BRIGHT + "  ── TERMİNAL ÇIKTISI (Son satırlar) ──" + Style.RESET_ALL)
    for line in terminal_out.split("\n")[-20:]:
        print(f"  {Fore.YELLOW}{line}{Style.RESET_ALL}")
    print()

    steps = ["terminal analiz ediyor...", "hataları tespit ediyor...", "çözüm hazırlıyor..."]
    print_steps(steps, ai_name)

    full_resp = []
    def on_chunk(chunk):
        full_resp.append(chunk)
        import sys
        sys.stdout.write(chunk)
        sys.stdout.flush()

    print(f"\n{Fore.GREEN + Style.BRIGHT}  ╔ {ai_name} ══════════════════════════════╗{Style.RESET_ALL}\n")
    resp = stream_chat(
        cfg, CHAT_HISTORY,
        f"Bu terminal çıktısını analiz et ve hataları tespit et:\n```\n{terminal_out}\n```",
        terminal_ctx=terminal_out,
        on_chunk=on_chunk
    )
    print(f"\n{Fore.GREEN + Style.BRIGHT}  ╚══════════════════════════════════════╝{Style.RESET_ALL}\n")

    CHAT_HISTORY.append({"role": "user", "content": "[Terminal analizi istendi]"})
    CHAT_HISTORY.append({"role": "assistant", "content": resp})

def do_reset(cfg):
    print()
    print(Fore.RED + Style.BRIGHT + "  ⚠ UYARI: Tüm veriler ve oturum bilgileri silinecek!")
    print(Fore.RED + "  Bu işlem geri alınamaz." + Style.RESET_ALL)
    print()
    confirm = get_input("Onaylamak için tekrar 'reset' yazın: ", Fore.RED).lower().strip()
    if confirm == "reset":
        new_cfg = reset_config()
        CHAT_HISTORY.clear()
        print_success("Oturum sıfırlandı. Program yeniden başlatılıyor...")
        time.sleep(1)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    else:
        print_info("Sıfırlama iptal edildi.")

def chat_loop(cfg):
    ai_name  = cfg["ai_name"]
    user_name = cfg["user_name"]
    gender   = cfg["gender"]

    show_capabilities(ai_name, user_name, gender)
    hr()

    while True:
        try:
            ts = get_timestamp()
            night_p = night_prefix()
            prompt = (
                f"{night_p}{Fore.WHITE + Style.BRIGHT}[{ts}] "
                f"{Fore.CYAN}{user_name}{Fore.WHITE} → "
                f"{Fore.YELLOW}{ai_name}{Fore.WHITE}: {Style.RESET_ALL}"
            )
            try:
                user_input = input(prompt).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                print_info("Çıkış yapılıyor...")
                break

            if not user_input:
                continue

            log_to_file(f"[{user_name}]: {user_input}")

            lower = user_input.lower()

            if lower in ["/cikis", "/çıkış", "çıkış", "cikis", "exit", "quit"]:
                print()
                typewriter(f"  Göreve hazır, {user_name} Reis. Elveda!", delay=0.018, color=Fore.GREEN)
                print()
                break

            if lower in ["/reset", "reset"]:
                do_reset(cfg)
                continue

            if lower in ["/temizle", "/cls", "/clear"]:
                print_banner()
                hr()
                continue

            if lower in ["/yardim", "/help", "help", "yardim", "yardım"]:
                show_help(ai_name, user_name)
                continue

            if lower == "/terminal":
                handle_terminal_read(cfg, ai_name, user_name)
                continue

            at_content = detect_at_mention(user_input, ai_name)
            if at_content:
                user_input = at_content
                terminal_ctx = get_terminal_output(60)
                if terminal_ctx:
                    user_input = f"{at_content}\n\n[Terminal bağlamı]\n```\n{terminal_ctx}\n```"

            handled_osint = False
            for oc in OSINT_CMDS:
                if lower.startswith(oc.strip()):
                    handle_osint_command(user_input, ai_name)
                    handled_osint = True
                    break

            if handled_osint:
                continue

            for name in SAYGILI_ISIMLER:
                if name.lower() in lower:
                    print()
                    typewriter(f"  {Fore.YELLOW + Style.BRIGHT}Büyüklerimize selam ve saygı olsun. {name} adını andın.{Style.RESET_ALL}", delay=0.015, color="")
                    print()

            steps = ["düşünüyor", "yanıt hazırlıyor", "kontrol ediyor"]
            print_steps(steps, ai_name)

            full_resp = []

            def on_chunk(chunk):
                full_resp.append(chunk)

            terminal_ctx = ""
            if any(kw in lower for kw in ["terminal", "hata", "error", "log", "çıktı", "output"]):
                terminal_ctx = get_terminal_output(40)

            print(f"\n{Fore.GREEN + Style.BRIGHT}  ╔ {ai_name} ══════════════════════════════╗{Style.RESET_ALL}\n  ", end="")

            resp = stream_chat(cfg, CHAT_HISTORY[-MAX_HISTORY:], user_input,
                               terminal_ctx=terminal_ctx, on_chunk=on_chunk)

            if not full_resp:
                print()
                print(resp, end="")

            print(f"\n\n{Fore.GREEN + Style.BRIGHT}  ╚══════════════════════════════════════╝{Style.RESET_ALL}\n")

            log_to_file(f"[{ai_name}]: {resp}")

            CHAT_HISTORY.append({"role": "user", "content": user_input})
            CHAT_HISTORY.append({"role": "assistant", "content": resp})

        except KeyboardInterrupt:
            print()
            print_info("Ctrl+C tespit edildi. Çıkmak için /cikis yazın.")
            continue

def main():
    cfg = load_config()

    if cfg.get("first_run", True):
        cfg = first_run_flow(cfg)
        save_config(cfg)

    print_banner()

    cfg = name_exchange_flow(cfg)
    save_config(cfg)

    chat_loop(cfg)

if __name__ == "__main__":
    main()

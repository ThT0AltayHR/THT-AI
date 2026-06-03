import sys
import time
import os
import threading
from colorama import init, Fore, Back, Style

init(autoreset=True)

BANNER = r"""
 ████████╗██╗  ██╗████████╗         █████╗ ██╗
    ██╔══╝██║  ██║╚══██╔══╝        ██╔══██╗██║
    ██║   ███████║   ██║    █████╗ ███████║██║
    ██║   ██╔══██║   ██║    ╚════╝ ██╔══██║██║
    ██║   ██║  ██║   ██║           ██║  ██║██║
    ╚═╝   ╚═╝  ╚═╝   ╚═╝           ╚═╝  ╚═╝╚═╝
"""

LOGO_LINES = [
    Fore.RED    + "  ╔══════════════════════════════════════════════╗",
    Fore.RED    + "  ║" + Fore.WHITE + "        TÜRK HACK TEAM  —  ANKA KUŞU          " + Fore.RED + "║",
    Fore.RED    + "  ║" + Fore.YELLOW + "         Vatan için kod, millet için bilgi.    " + Fore.RED + "║",
    Fore.RED    + "  ║" + Fore.CYAN  + "         Geliştirici: THT Bünyesi              " + Fore.RED + "║",
    Fore.RED    + "  ║" + Fore.GREEN + "         https://www.turkhackteam.org          " + Fore.RED + "║",
    Fore.RED    + "  ╚══════════════════════════════════════════════╝",
]

SAYGILI_ISIMLER = [
    "B0YNER", "SALDIRGAN", "VETRAN7", "ZORROKİN", "ARCHİEN"
]

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    clear_screen()
    print(Fore.RED + Style.BRIGHT + BANNER)
    for line in LOGO_LINES:
        print(line)
        time.sleep(0.04)
    print()
    saygili = "  " + Fore.YELLOW + "🕊  Saygı Duruşu: " + Fore.WHITE + " | ".join(SAYGILI_ISIMLER)
    print(saygili)
    print(Fore.RED + "  " + "─" * 48)
    print()

def typewriter(text, delay=0.018, color=None, end="\n"):
    if color:
        sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write(Style.RESET_ALL + end)
    sys.stdout.flush()

def loading_animation(label, stop_event, color=Fore.CYAN):
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f"\r{color}{frames[i % len(frames)]}  {label}...{Style.RESET_ALL}")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write("\r" + " " * (len(label) + 10) + "\r")
    sys.stdout.flush()

def start_loading(label, color=Fore.CYAN):
    stop = threading.Event()
    t = threading.Thread(target=loading_animation, args=(label, stop, color), daemon=True)
    t.start()
    return stop, t

def stop_loading(stop_event, thread):
    stop_event.set()
    thread.join()

def print_steps(steps, ai_name):
    for step in steps:
        typewriter(f"  {Fore.CYAN}◈  {ai_name} {step}", delay=0.015, color="")
        time.sleep(0.3)

def colorize_response(text):
    import re
    lines = text.split("\n")
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("##") or stripped.startswith("###"):
            result.append(Fore.GREEN + Style.BRIGHT + line + Style.RESET_ALL)
        elif stripped.startswith("#"):
            result.append(Fore.GREEN + Style.BRIGHT + line + Style.RESET_ALL)
        elif stripped.startswith("!!! ") or stripped.upper() == stripped and len(stripped) > 4 and stripped.isalpha() is False and len(stripped) < 60:
            if any(kw in stripped.upper() for kw in ["UYARI", "KRİTİK", "TEHLİKE", "HATA", "ERROR", "CRITICAL", "DANGER", "ZAFIYET"]):
                result.append(Fore.RED + Style.BRIGHT + line + Style.RESET_ALL)
            else:
                result.append(line)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            result.append(Fore.BLUE + line + Style.RESET_ALL)
        elif re.match(r"^\d+\.", stripped):
            result.append(Fore.BLUE + line + Style.RESET_ALL)
        elif "```" in stripped:
            result.append(Fore.YELLOW + line + Style.RESET_ALL)
        else:
            result.append(line)
    return "\n".join(result)

def print_colored_response(text, ai_name, delay=0.008):
    formatted = colorize_response(text)
    print(f"\n{Fore.GREEN + Style.BRIGHT}  ╔ {ai_name} ══════════════════════════════╗{Style.RESET_ALL}")
    print()
    lines = formatted.split("\n")
    for line in lines:
        if line.strip():
            sys.stdout.write("  ")
            for char in line:
                sys.stdout.write(char)
                sys.stdout.flush()
                time.sleep(delay)
            sys.stdout.write("\n")
        else:
            print()
    print(f"\n{Fore.GREEN + Style.BRIGHT}  ╚══════════════════════════════════════╝{Style.RESET_ALL}\n")

def hr(color=Fore.RED):
    print(color + "  " + "─" * 50 + Style.RESET_ALL)

def print_error(msg):
    print(f"\n{Fore.RED + Style.BRIGHT}  ✗ HATA: {msg}{Style.RESET_ALL}\n")

def print_info(msg):
    print(f"\n{Fore.BLUE}  ℹ  {msg}{Style.RESET_ALL}\n")

def print_success(msg):
    print(f"\n{Fore.GREEN + Style.BRIGHT}  ✔  {msg}{Style.RESET_ALL}\n")

def print_warning(msg):
    print(f"\n{Fore.YELLOW + Style.BRIGHT}  ⚠  {msg}{Style.RESET_ALL}\n")

def section_title(title):
    print(f"\n{Fore.GREEN + Style.BRIGHT}  ┌─ {title} {'─' * max(0, 42 - len(title))}┐{Style.RESET_ALL}")

def get_input(prompt, color=Fore.WHITE):
    try:
        return input(f"{color}  ► {prompt}{Style.RESET_ALL}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""

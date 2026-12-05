import io
import os
import sys
import json
import wave
import time
import base64
import socket
import ctypes
import ctypes.wintypes
import winreg
import zipfile
import traceback
import webbrowser
import subprocess
import threading
import queue
from collections import deque
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox
import requests
import customtkinter as ctk
import numpy as np
import pyaudiowpatch as pyaudio
import pystray
from PIL import Image, ImageDraw
from google import genai
from google.genai import types

# ================= PODSTAWOWA KONFIGURACJA =================
APP_NAME = "MoneyLiveTranslator"
APP_PUBLISHER = "MoneyMitchStudios"
APP_VERSION = "2.8.3"

CPU_RUNTIME_DIR_NAME = "cpu_blas"
GPU_RUNTIME_DIR_NAME = "gpu_runtime"

if getattr(sys, "frozen", False):
    RESOURCE_DIR = sys._MEIPASS
    EXECUTABLE_CMD = f'"{sys.executable}"'
else:
    RESOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
    EXECUTABLE_CMD = f'"{sys.executable}" "{os.path.abspath(__file__)}"'

DATA_DIR = os.path.join(os.environ.get("APPDATA", RESOURCE_DIR), APP_NAME)
DEFAULT_MODELS_DIR = os.path.join(DATA_DIR, "models")
DEFAULT_LOG_DIR = os.path.join(DATA_DIR, "logs")
DEFAULT_CRASH_DIR = os.path.join(DATA_DIR, "crash_logs")
GPU_PACKS_DIR = os.path.join(DATA_DIR, GPU_RUNTIME_DIR_NAME)

for _d in (DATA_DIR, DEFAULT_MODELS_DIR, DEFAULT_LOG_DIR, DEFAULT_CRASH_DIR):
    os.makedirs(_d, exist_ok=True)

CONFIG_PATH = os.path.join(DATA_DIR, "config.json")
LOGO_PATH = os.path.join(RESOURCE_DIR, "logo.png")
ACTIVE_CRASH_DIR = DEFAULT_CRASH_DIR

GPU_PACK_URLS = {
    "NVIDIA": "https://github.com/MoneyMitchStudios/MoneyLiveTranslator/releases/download/mf/whisper-nvidia-cuda.zip",
    "AMD": "https://github.com/MoneyMitchStudios/MoneyLiveTranslator/releases/download/mf/whisper-amd-vulkan.zip",
}

# Paleta (Modern Minimalist Dark + Emerald)
BG_MAIN = "#0B0E14"
BG_SIDEBAR = "#11161F"
BG_CARD = "#161C26"
BG_INPUT = "#0E131B"
BORDER_COLOR = "#232B38"
ACCENT = "#10B981"
ACCENT_HOVER = "#059669"
DANGER = "#EF4444"
DANGER_HOVER = "#DC2626"
TEXT_PRIMARY = "#F3F4F6"
TEXT_MUTED = "#8B949E"

PROVIDERS = {
    "Gemini": ["gemini-4-argon", "gemini-4-hydrogen", "gemini-4-neon", "gemini-4-carbon", "gemini-3.5-flash-lite"],
    "Groq (Whisper + Llama)": ["whisper-large-v3-turbo"],
    "OpenAI (Whisper + GPT)": ["whisper-1"],
    "Offline (Lokalny Whisper)": [
        "ggml-tiny.bin",
        "ggml-base-q5_1.bin",
        "ggml-base.bin",
        "ggml-small-q5_1.bin",
        "ggml-small.bin",
        "ggml-medium-q5_0.bin",
        "ggml-large-v3-turbo-q5_0.bin",
        "ggml-large-v3-turbo-q8_0.bin",
        "ggml-large-v3-q5_0.bin",
    ],
}

MODEL_DESCRIPTIONS = {
    "Polski": {
        "gemini-4-argon": "Chmura (Google) • Najwyższa jakość tłumaczeń i świetne rozumienie kontekstu. Zero obciążenia PC.",
        "gemini-4-hydrogen": "Chmura (Google) • Bardzo szybki model, świetny balans między opóźnieniem a jakością.",
        "gemini-4-neon": "Chmura (Google) • Lekki i błyskawiczny — idealny do szybkich rozmów w grach.",
        "gemini-4-carbon": "Chmura (Google) • Zaawansowany model do trudnych akcentów i złożonych wypowiedzi.",
        "gemini-3.5-flash-lite": "Chmura (Google) • Ultralekki i najtańszy w użyciu, bardzo niskie opóźnienia.",
        "whisper-large-v3-turbo": "Chmura (Groq) • Błyskawiczne rozpoznawanie mowy + tłumaczenie Llama 3.3. Zero obciążenia PC.",
        "whisper-1": "Chmura (OpenAI) • Niezawodny Whisper + tłumaczenie GPT-4o-mini. Płatne API.",
        "ggml-tiny.bin": "~75 MB • Najszybszy, na bardzo słabe CPU. Podstawowa dokładność (może przekręcać słowa).",
        "ggml-base-q5_1.bin": "~60 MB • Ultralekki i szybki (CPU). Dobry do prostych, wyraźnych rozmów bez spadków FPS.",
        "ggml-base.bin": "~142 MB • Lekki, szybki na każdym CPU. Dobry wybór na start.",
        "ggml-small-q5_1.bin": "~181 MB • Złoty środek na CPU — wyraźnie lepsza jakość przy niskim obciążeniu.",
        "ggml-small.bin": "~466 MB • Bardzo dokładny na mocniejsze CPU lub GPU. Świetnie radzi sobie ze slangiem.",
        "ggml-medium-q5_0.bin": "~539 MB • Wysoka precyzja i trudne akcenty. Zalecane mocne CPU lub karta GPU.",
        "ggml-large-v3-turbo-q5_0.bin": "~574 MB • Topowa szybkość i jakość. Zalecane GPU (NVIDIA RTX / AMD).",
        "ggml-large-v3-turbo-q8_0.bin": "~874 MB • Bardzo wysoka jakość rozpoznawania. Wymaga GPU (min. 4 GB VRAM).",
        "ggml-large-v3-q5_0.bin": "~1.08 GB • Maksymalna dokładność (najtrudniejsze akcenty i szum). Wymaga mocnego GPU.",
    },
    "English": {
        "gemini-4-argon": "Cloud (Google) • Top translation quality and context awareness. Zero PC load.",
        "gemini-4-hydrogen": "Cloud (Google) • Very fast model with a great balance of latency and quality.",
        "gemini-4-neon": "Cloud (Google) • Lightweight and ultra-fast — ideal for fast-paced gaming.",
        "gemini-4-carbon": "Cloud (Google) • Advanced model for tough accents and complex speech.",
        "gemini-3.5-flash-lite": "Cloud (Google) • Ultra-lightweight and lowest cost, minimal latency.",
        "whisper-large-v3-turbo": "Cloud (Groq) • Blazing-fast speech recognition + Llama 3.3 translation. Zero PC load.",
        "whisper-1": "Cloud (OpenAI) • Reliable Whisper + GPT-4o-mini translation. Paid API.",
        "ggml-tiny.bin": "~75 MB • Fastest, for very weak CPUs. Basic accuracy (may miss words).",
        "ggml-base-q5_1.bin": "~60 MB • Ultra-light and fast (CPU). Good for clear speech with zero FPS drop.",
        "ggml-base.bin": "~142 MB • Lightweight, fast on any CPU. Great starting point.",
        "ggml-small-q5_1.bin": "~181 MB • Sweet spot for CPU — much better accuracy with low overhead.",
        "ggml-small.bin": "~466 MB • Very accurate on stronger CPUs or GPUs. Handles slang well.",
        "ggml-medium-q5_0.bin": "~539 MB • High precision and accents. Recommended strong CPU or GPU.",
        "ggml-large-v3-turbo-q5_0.bin": "~574 MB • Top speed and quality. Recommended GPU (NVIDIA RTX / AMD).",
        "ggml-large-v3-turbo-q8_0.bin": "~874 MB • Very high recognition accuracy. Requires GPU (min. 4 GB VRAM).",
        "ggml-large-v3-q5_0.bin": "~1.08 GB • Maximum accuracy (heavy accents & noise). Requires strong GPU.",
    },
}

MODEL_URLS = {
    "ggml-tiny.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin",
    "ggml-base-q5_1.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base-q5_1.bin",
    "ggml-base.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin",
    "ggml-small-q5_1.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small-q5_1.bin",
    "ggml-small.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin",
    "ggml-medium-q5_0.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium-q5_0.bin",
    "ggml-large-v3-turbo-q5_0.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin",
    "ggml-large-v3-turbo-q8_0.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q8_0.bin",
    "ggml-large-v3-q5_0.bin": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-q5_0.bin",
}

API_KEY_URLS = {
    "gemini_key": "https://aistudio.google.com/apikey",
    "groq_key": "https://console.groq.com/keys",
    "openai_key": "https://platform.openai.com/api-keys",
    "deepl_key": "https://www.deepl.com/your-account/keys",
}

CHANGELOG_TEXT = """v2.8.3 (Aktualna)
• Automatyczne pobieranie i wypakowywanie paczki GPU (NVIDIA / AMD) przy pierwszym włączeniu trybu Offline
• Bezpieczny fallback do folderu cpu_blas w razie błędu sieci lub braku paczki GPU

v2.8.2
• Zmieniono nazwę głównego folderu silnika CPU/BLAS na 'cpu_blas'
• Dodano automatyczne wykrywanie karty graficznej (NVIDIA / AMD / Intel)
• Dodano pobieranie i wypakowywanie paczek GPU (NVIDIA CUDA / AMD Vulkan) z wydania GitHub Releases (tag/mf)

v2.8.1
• Naprawiono błąd 'Read timed out' dla dużych modeli Whisper (timeout 90 s, start serwera 30 s)
• Zaktualizowano wydawcę aplikacji na MoneyMitchStudios

v2.8
• Minimalistyczny interfejs z bocznym menu i kartami — zero scrollowania
• Możliwość zmiany rozmiaru okna oraz opcja zachowania przycisku X (tray / zamknięcie)

v2.7
• Opisy wszystkich modeli (rozmiar, szybkość, dokładność, zalecany sprzęt CPU/GPU)

v2.6
• 9 modeli Whisper, menedżer usuwania, limit wątków CPU (-t) i GPU toggle, DPAPI, crash logi, Historia, PTT

v2.5
• Pobieranie modeli Whispera na żądanie z paskiem postępu

v2.4
• Własne skróty klawiszowe oraz personalizacja kolorów i ramki napisów

v2.3
• Konwersja audio 16 kHz Mono, filtr halucynacji, wybór języka mówiącego, Windows Mutex

v2.2
• Integracja lokalnego serwera whisper-server.exe + darmowe tłumaczenie na polski + poprawka WASAPI

v2.0
• Nowy interfejs CustomTkinter (Dark + Emerald), Groq, OpenAI, DeepL, tryb click-through

v1.5
• Tłumaczenie dwustronne (system + mikrofon), detekcja mowy (VAD), tray i logi .txt

v1.0
• Pierwsze wydanie: WASAPI Loopback, tłumaczenie Gemini, nakładka napisów
"""

TARGET_LANGUAGES = ["polski", "angielski", "niemiecki", "holenderski", "hiszpański", "francuski", "ukraiński"]

SOURCE_LANGUAGES = {
    "Auto": "auto", "Angielski": "en", "Polski": "pl", "Niemiecki": "de",
    "Holenderski": "nl", "Hiszpański": "es", "Francuski": "fr", "Ukraiński": "uk",
}

HOTKEY_MAP = {
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "Insert": 0x2D, "Home": 0x24, "PageUp": 0x21, "PageDown": 0x22, "Pause": 0x13,
    "LAlt": 0xA4, "LCtrl": 0xA2, "CapsLock": 0x14, "V": 0x56, "T": 0x54,
    "Num 0": 0x60, "Num 1": 0x61, "Num 2": 0x62, "Num 3": 0x63, "Num 4": 0x64,
    "Num 5": 0x65, "Num 6": 0x66, "Num 7": 0x67, "Num 8": 0x68, "Num 9": 0x69,
}

DEEPL_LANG_MAP = {
    "polski": "PL", "angielski": "EN-US", "niemiecki": "DE",
    "holenderski": "NL", "hiszpański": "ES", "francuski": "FR", "ukraiński": "UK",
}

FREE_LANG_MAP = {
    "polski": "pl", "angielski": "en", "niemiecki": "de",
    "holenderski": "nl", "hiszpański": "es", "francuski": "fr", "ukraiński": "uk",
}

HALLUCINATIONS = {
    "[blank_audio]", "(blank audio)", "[music]", "(music)", "[applause]",
    "thank you.", "thank you for watching.", "thanks for watching.",
    "thanks for watching!", "thank you for watching!", "you",
    "dziękuję za uwagę.", "dziękuję.", "napisy stworzone przez",
    "subtitles by", "amara.org", "mbc", "bye.", "bye",
}

TRANSLATIONS = {
    "Polski": {
        "tab_audio": "Dźwięk", "tab_ai": "Silnik AI", "tab_subs": "Napisy", "tab_history": "Historia", "tab_settings": "Ustawienia",
        "sec_sys_audio": "ŹRÓDŁO SYSTEMOWE", "sec_vad": "DETEKCJA MOWY (VAD)", "sec_mic": "MIKROFON (DWUSTRONNE)",
        "sec_engine": "WYBÓR SILNIKA I MODELU", "sec_config": "KONFIGURACJA",
        "sec_dims": "WYMIARY I CZAS", "sec_style": "WYGLĄD I ZACHOWANIE",
        "sec_general": "OGÓLNE I SKRÓTY", "sec_dirs": "KATALOGI APLIKACJI",
        "audio_src": "Urządzenie wyjściowe", "translate_to": "Tłumacz na",
        "source_lang": "Język mówiącego", "sensitivity": "Czułość", "level": "Poziom", "threshold": "Próg",
        "vad_pause": "Pauza po zdaniu", "normalize_audio": "Normalizuj ciche głosy",
        "mic_toggle": "Tłumacz też mój mikrofon", "ptt_toggle": "Push-to-Talk",
        "engine": "Silnik", "model": "Model", "cpu_threads": "Wątki CPU", "use_gpu": "Użyj GPU (jeśli dostępne)",
        "custom_prompt": "Własny słownik / nazwy gier",
        "gpu_detected": "Wykryte GPU:", "gpu_none": "Brak dedykowanego GPU (tryb CPU/BLAS)",
        "gpu_pack_ready": "✓ Paczka GPU gotowa", "gpu_pack_missing": "Paczka GPU niepobrana",
        "btn_dl_gpu": "Pobierz paczkę GPU", "gpu_downloading": "Pobieranie paczki GPU...",
        "gpu_dl_done": "Pobrano i wypakowano paczkę GPU!", "gpu_dl_err": "Błąd paczki GPU",
        "model_ready": "✓ Gotowy", "model_missing": "Brak na dysku",
        "btn_download": "Pobierz", "btn_delete": "Usuń", "dl_downloading": "Pobieranie...",
        "dl_done": "Pobrano model!", "dl_error": "Błąd pobierania", "del_done": "Usunięto model.",
        "err_no_model": "Najpierw pobierz wybrany model w zakładce Silnik AI.",
        "key_gemini": "Klucz Gemini", "key_groq": "Klucz Groq",
        "key_openai": "Klucz OpenAI", "key_deepl": "Klucz DeepL (opcja)",
        "get_key": "Pobierz klucz ↗", "test_conn": "Testuj połączenie",
        "test_ok": "✓ Połączenie działa!", "test_fail": "Błąd połączenia",
        "remember_ctx": "Pamiętaj rozmowę", "use_deepl": "Użyj DeepL",
        "font": "Czcionka", "opacity": "Przezroczystość", "lines": "Linijki",
        "hide_after": "Znikają po", "bilingual": "Pokaż też oryginał",
        "position": "Pozycja", "pos_top": "Góra", "pos_bottom": "Dół", "pos_custom": "Własna",
        "click_through": "Klikaj przez napisy (gry)", "test_subs": "Testuj napisy",
        "test_sample": "Przykładowe tłumaczenie napisów na ekranie",
        "text_color": "Kolor tekstu", "bg_color": "Kolor tła", "show_border": "Ramka",
        "hist_empty": "Brak historii w tej sesji.", "btn_copy": "Kopiuj wszystko", "btn_clear": "Wyczyść", "copied": "Skopiowano!",
        "app_lang": "Język programu", "save_logs": "Zapisuj historię (.txt)",
        "close_to_tray": "Zamykanie (X) minimalizuje do traya",
        "dir_logs": "Logi historii", "dir_crash": "Crash logi", "dir_models": "Modele Whisper",
        "choose_folder": "Zmień", "open_folder": "Otwórz",
        "autostart": "Uruchamiaj z Windows", "reset_cfg": "Resetuj domyślne",
        "reset_confirm": "Czy na pewno przywrócić ustawienia domyślne (klucze API zostaną wyczyszczone)?",
        "hk_toggle": "Start / Stop", "hk_hide": "Ukryj napisy",
        "btn_start": "▶  Start", "btn_stop": "⏹  Stop", "btn_tray": "Ukryj",
        "badge_idle": "● STOP", "badge_live": "● NA ŻYWO",
        "status_ready": "Gotowy.", "status_listening": "Nasłuchuję...",
        "status_translating": "Tłumaczę...", "status_done": "Przetłumaczono", "status_stopped": "Zatrzymano",
        "err_no_key": "Brak klucza API — wklej go w zakładce Silnik AI.",
        "err_no_device": "Wybierz źródło dźwięku w zakładce Dźwięk.",
        "err_audio": "Błąd audio", "err_log": "Błąd logu", "err_ai": "Błąd AI",
        "tray_show": "Pokaż okno", "tray_toggle": "Start / Stop", "tray_quit": "Zamknij",
        "overlay_listening": "Nasłuchuję...", "you_prefix": "[TY] ",
        "about_title": "O aplikacji & Changelog",
    },
    "English": {
        "tab_audio": "Audio", "tab_ai": "AI Engine", "tab_subs": "Subtitles", "tab_history": "History", "tab_settings": "Settings",
        "sec_sys_audio": "SYSTEM AUDIO", "sec_vad": "SPEECH DETECTION (VAD)", "sec_mic": "MICROPHONE (TWO-WAY)",
        "sec_engine": "ENGINE & MODEL", "sec_config": "CONFIGURATION",
        "sec_dims": "SIZE & TIMING", "sec_style": "APPEARANCE & BEHAVIOR",
        "sec_general": "GENERAL & HOTKEYS", "sec_dirs": "APPLICATION FOLDERS",
        "audio_src": "Output device", "translate_to": "Translate to",
        "source_lang": "Spoken language", "sensitivity": "Sensitivity", "level": "Level", "threshold": "Limit",
        "vad_pause": "Sentence pause", "normalize_audio": "Normalize quiet voices",
        "mic_toggle": "Also translate my mic", "ptt_toggle": "Push-to-Talk",
        "engine": "Engine", "model": "Model", "cpu_threads": "CPU threads", "use_gpu": "Use GPU (if available)",
        "custom_prompt": "Custom dictionary / game terms",
        "gpu_detected": "Detected GPU:", "gpu_none": "No dedicated GPU (CPU/BLAS mode)",
        "gpu_pack_ready": "✓ GPU pack ready", "gpu_pack_missing": "GPU pack not downloaded",
        "btn_dl_gpu": "Download GPU pack", "gpu_downloading": "Downloading GPU pack...",
        "gpu_dl_done": "GPU pack downloaded & extracted!", "gpu_dl_err": "GPU pack error",
        "model_ready": "✓ Ready", "model_missing": "Not downloaded",
        "btn_download": "Download", "btn_delete": "Delete", "dl_downloading": "Downloading...",
        "dl_done": "Model downloaded!", "dl_error": "Download error", "del_done": "Model deleted.",
        "err_no_model": "Download the selected model in AI Engine first.",
        "key_gemini": "Gemini Key", "key_groq": "Groq Key",
        "key_openai": "OpenAI Key", "key_deepl": "DeepL Key (optional)",
        "get_key": "Get API key ↗", "test_conn": "Test connection",
        "test_ok": "✓ Connection OK!", "test_fail": "Connection failed",
        "remember_ctx": "Keep context", "use_deepl": "Use DeepL",
        "font": "Font size", "opacity": "Opacity", "lines": "Lines",
        "hide_after": "Hide after", "bilingual": "Also show original",
        "position": "Position", "pos_top": "Top", "pos_bottom": "Bottom", "pos_custom": "Custom",
        "click_through": "Click-through (games)", "test_subs": "Test subtitles",
        "test_sample": "Sample live subtitle preview on screen",
        "text_color": "Text color", "bg_color": "Bg color", "show_border": "Border",
        "hist_empty": "No history in this session yet.", "btn_copy": "Copy all", "btn_clear": "Clear", "copied": "Copied!",
        "app_lang": "App language", "save_logs": "Save history (.txt)",
        "close_to_tray": "Close (X) minimizes to tray",
        "dir_logs": "History logs", "dir_crash": "Crash logs", "dir_models": "Whisper models",
        "choose_folder": "Change", "open_folder": "Open",
        "autostart": "Start with Windows", "reset_cfg": "Reset defaults",
        "reset_confirm": "Reset all settings to defaults (API keys will be cleared)?",
        "hk_toggle": "Start / Stop", "hk_hide": "Hide subtitles",
        "btn_start": "▶  Start", "btn_stop": "⏹  Stop", "btn_tray": "Hide",
        "badge_idle": "● IDLE", "badge_live": "● LIVE",
        "status_ready": "Ready.", "status_listening": "Listening...",
        "status_translating": "Translating...", "status_done": "Translated", "status_stopped": "Stopped",
        "err_no_key": "Missing API key — paste it in AI Engine.",
        "err_no_device": "Select an audio source in Audio.",
        "err_audio": "Audio error", "err_log": "Log error", "err_ai": "AI error",
        "tray_show": "Show window", "tray_toggle": "Start / Stop", "tray_quit": "Quit",
        "overlay_listening": "Listening...", "you_prefix": "[YOU] ",
        "about_title": "About & Changelog",
    },
}
# ===========================================================

ctk.set_appearance_mode("dark")


# ================= WYKRYWANIE GPU I POBIERANIE PACZEK =================
def detect_gpu() -> dict:
    """Wykrywa kartę graficzną w systemie Windows (NVIDIA / AMD / Intel)."""
    info = {"vendor": "CPU", "name": "", "url": None}
    try:
        ps_cmd = "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            text=True, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, timeout=6,
        )
        names = [line.strip() for line in out.splitlines() if line.strip()]
        for name in names:
            upper = name.upper()
            if "NVIDIA" in upper or "GEFORCE" in upper or "RTX" in upper or "GTX" in upper:
                return {"vendor": "NVIDIA", "name": name, "url": GPU_PACK_URLS["NVIDIA"]}
        for name in names:
            upper = name.upper()
            if "AMD" in upper or "RADEON" in upper:
                return {"vendor": "AMD", "name": name, "url": GPU_PACK_URLS["AMD"]}
        if names:
            return {"vendor": "OTHER", "name": names[0], "url": None}
    except Exception:
        pass
    return info


def is_gpu_pack_ready(vendor: str) -> bool:
    if vendor not in GPU_PACK_URLS:
        return False
    if not os.path.isdir(GPU_PACKS_DIR):
        return False
    if not os.path.exists(os.path.join(GPU_PACKS_DIR, "whisper-server.exe")):
        return False
    if vendor == "NVIDIA":
        return os.path.exists(os.path.join(GPU_PACKS_DIR, "ggml-cuda.dll"))
    if vendor == "AMD":
        return os.path.exists(os.path.join(GPU_PACKS_DIR, "ggml-vulkan.dll")) or os.path.exists(os.path.join(GPU_PACKS_DIR, "ggml-blas.dll"))
    return False


def download_and_extract_gpu_pack(vendor: str, stop_check=None) -> tuple[bool, str]:
    """Pobiera paczkę ZIP z GitHub Releases (tag/mf) i wypakowuje ją do GPU_PACKS_DIR."""
    url = GPU_PACK_URLS.get(vendor)
    if not url:
        return False, "Brak URL paczki GPU"
    os.makedirs(GPU_PACKS_DIR, exist_ok=True)
    zip_part = os.path.join(GPU_PACKS_DIR, f"{vendor.lower()}_pack.zip.part")
    try:
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(zip_part, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 512):
                    if stop_check and stop_check():
                        return False, "Anulowano"
                    if chunk:
                        f.write(chunk)
        with zipfile.ZipFile(zip_part, "r") as zf:
            zf.extractall(GPU_PACKS_DIR)
        return True, "OK"
    except Exception as e:
        return False, str(e)[:60]
    finally:
        try:
            if os.path.exists(zip_part):
                os.remove(zip_part)
        except Exception:
            pass


# ================= CRASH LOGGING =================
def write_crash_log(exc_type, exc_value, exc_tb, context: str = "MainThread"):
    try:
        os.makedirs(ACTIVE_CRASH_DIR, exist_ok=True)
        now = datetime.now()
        path = os.path.join(ACTIVE_CRASH_DIR, f"crash_{now.strftime('%Y-%m-%d')}.log")
        tb_text = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"\n=== [{now.strftime('%Y-%m-%d %H:%M:%S')}] {APP_NAME} {APP_VERSION} ({context}) ===\n")
            f.write(tb_text)
            f.flush()
    except Exception:
        pass


sys.excepthook = lambda t, v, tb: write_crash_log(t, v, tb, "MainThread")
threading.excepthook = lambda args: write_crash_log(args.exc_type, args.exc_value, args.exc_traceback, getattr(args.thread, "name", "Thread"))


# ================= SZYFROWANIE KLUCZY (WINDOWS DPAPI) =================
class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


def dpapi_encrypt(plaintext: str) -> str:
    if not plaintext:
        return ""
    try:
        raw = plaintext.encode("utf-8")
        buf = (ctypes.c_byte * len(raw))(*raw)
        blob_in = DATA_BLOB(len(raw), buf)
        blob_out = DATA_BLOB()
        if ctypes.windll.crypt32.CryptProtectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
            enc = ctypes.string_at(blob_out.pbData, blob_out.cbData)
            ctypes.windll.kernel32.LocalFree(blob_out.pbData)
            return "dpapi:" + base64.b64encode(enc).decode("ascii")
    except Exception:
        pass
    return plaintext


def dpapi_decrypt(stored: str) -> str:
    if not stored:
        return ""
    if not stored.startswith("dpapi:"):
        return stored
    try:
        raw = base64.b64decode(stored[6:])
        buf = (ctypes.c_byte * len(raw))(*raw)
        blob_in = DATA_BLOB(len(raw), buf)
        blob_out = DATA_BLOB()
        if ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
            dec = ctypes.string_at(blob_out.pbData, blob_out.cbData).decode("utf-8")
            ctypes.windll.kernel32.LocalFree(blob_out.pbData)
            return dec
    except Exception:
        pass
    return ""


# ================= POMOCNICZE =================
def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def find_model_path(model_filename: str, models_dir: str) -> str | None:
    for folder in (models_dir, DEFAULT_MODELS_DIR, os.path.join(RESOURCE_DIR, CPU_RUNTIME_DIR_NAME)):
        if not folder:
            continue
        candidate = os.path.join(folder, model_filename)
        if os.path.exists(candidate) and os.path.getsize(candidate) > 1024 * 1024:
            return candidate
    return None


def get_default_config() -> dict:
    return {
        "ui_lang": "Polski",
        "provider": "Offline (Lokalny Whisper)",
        "model": "ggml-base.bin",
        "source_lang": "Auto",
        "cpu_threads": max(2, min(4, (os.cpu_count() or 4) // 2)),
        "use_gpu": True,
        "custom_prompt": "",
        "gemini_key": os.environ.get("GEMINI_API_KEY", ""),
        "groq_key": "",
        "openai_key": "",
        "deepl_key": "",
        "use_deepl": False,
        "use_context": True,
        "device_name": "",
        "language": "polski",
        "normalize_audio": True,
        "mic_enabled": False,
        "mic_name": "",
        "mic_language": "angielski",
        "ptt_enabled": False,
        "ptt_key": "V",
        "threshold": 50,
        "vad_silence": 0.7,
        "font_size": 15,
        "overlay_alpha": 0.84,
        "overlay_pos": "top",
        "custom_x": None,
        "custom_y": None,
        "history_lines": 2,
        "bilingual": False,
        "click_through": True,
        "hide_after": 6,
        "sub_text_color": "#F9FAFB",
        "sub_bg_color": "#0B0E14",
        "sub_border": True,
        "hotkey_toggle": "F8",
        "hotkey_hide": "F9",
        "close_to_tray": True,
        "save_logs": True,
        "log_dir": DEFAULT_LOG_DIR,
        "crash_dir": DEFAULT_CRASH_DIR,
        "models_dir": DEFAULT_MODELS_DIR,
        "autostart": False,
    }


def load_config() -> dict:
    global ACTIVE_CRASH_DIR
    defaults = get_default_config()
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k in ("gemini_key", "groq_key", "openai_key", "deepl_key"):
                    if k in data and isinstance(data[k], str):
                        data[k] = dpapi_decrypt(data[k])
                defaults.update(data)
        except Exception:
            pass
    if defaults["ui_lang"] not in TRANSLATIONS:
        defaults["ui_lang"] = "Polski"
    if defaults["provider"] not in PROVIDERS:
        defaults["provider"] = "Offline (Lokalny Whisper)"
        defaults["model"] = "ggml-base.bin"
    if defaults["source_lang"] not in SOURCE_LANGUAGES:
        defaults["source_lang"] = "Auto"
    for hk in ("hotkey_toggle", "hotkey_hide", "ptt_key"):
        if defaults[hk] not in HOTKEY_MAP:
            defaults[hk] = get_default_config()[hk]
    ACTIVE_CRASH_DIR = defaults.get("crash_dir") or DEFAULT_CRASH_DIR
    os.makedirs(defaults.get("models_dir") or DEFAULT_MODELS_DIR, exist_ok=True)
    return defaults


def save_config(cfg: dict):
    global ACTIVE_CRASH_DIR
    ACTIVE_CRASH_DIR = cfg.get("crash_dir") or DEFAULT_CRASH_DIR
    try:
        to_save = dict(cfg)
        for k in ("gemini_key", "groq_key", "openai_key", "deepl_key"):
            to_save[k] = dpapi_encrypt(to_save.get(k, ""))
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(to_save, f, indent=4, ensure_ascii=False)
    except Exception:
        pass


def set_windows_autostart(enabled: bool):
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        )
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, EXECUTABLE_CMD)
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass


def load_or_create_logo(size=(64, 64), status_dot: str = None) -> Image.Image:
    img = None
    if os.path.exists(LOGO_PATH):
        try:
            img = Image.open(LOGO_PATH).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        except Exception:
            img = None
    if img is None:
        img = Image.new("RGBA", size, (14, 17, 22, 255))
        draw = ImageDraw.Draw(img)
        w, h = size
        draw.rounded_rectangle((2, 2, w - 3, h - 3), radius=14, fill=(14, 17, 22, 255), outline=(16, 185, 129, 255), width=2)
        bars = [0.25, 0.55, 0.78, 0.45, 0.78, 0.55, 0.25]
        bar_w = max(3, w // 14)
        gap = max(2, w // 22)
        start_x = (w - (len(bars) * bar_w + (len(bars) - 1) * gap)) // 2
        for i, ratio in enumerate(bars):
            bh = int(h * 0.65 * ratio)
            x0 = start_x + i * (bar_w + gap)
            y0 = (h - bh) // 2
            color = (243, 244, 246, 255) if i in (2, 3, 4) else (16, 185, 129, 255)
            draw.rounded_rectangle((x0, y0, x0 + bar_w, y0 + bh), radius=2, fill=color)
    if status_dot in ("live", "idle"):
        draw = ImageDraw.Draw(img)
        w, h = size
        r = max(6, w // 5)
        dot_color = (16, 185, 129, 255) if status_dot == "live" else (139, 148, 158, 255)
        draw.ellipse((w - r * 2 - 2, h - r * 2 - 2, w - 2, h - 2), fill=dot_color, outline=(14, 17, 22, 255), width=2)
    return img


def pcm_to_wav_16k_mono(pcm_data: bytes, channels: int, rate: int, normalize: bool = True) -> bytes:
    audio = np.frombuffer(pcm_data, dtype=np.int16)
    if audio.size == 0:
        return b""
    if channels > 1:
        trim = (audio.size // channels) * channels
        audio = audio[:trim].reshape(-1, channels).mean(axis=1)
    else:
        audio = audio.astype(np.float32)

    if normalize:
        peak = float(np.max(np.abs(audio)))
        if 150.0 < peak < 24000.0:
            gain = min(6.0, 26000.0 / peak)
            audio = audio * gain

    if rate != 16000 and audio.size > 1:
        target_len = max(1, int(audio.size * 16000 / rate))
        old_idx = np.linspace(0, audio.size - 1, num=audio.size, dtype=np.float32)
        new_idx = np.linspace(0, audio.size - 1, num=target_len, dtype=np.float32)
        audio = np.interp(new_idx, old_idx, audio)

    pcm_16k = np.clip(audio, -32768, 32767).astype(np.int16).tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm_16k)
    return buf.getvalue()


def is_hallucination(text: str) -> bool:
    clean = text.strip().lower()
    if len(clean) < 2:
        return True
    if clean in HALLUCINATIONS:
        return True
    if (clean.startswith("[") and clean.endswith("]")) or (clean.startswith("(") and clean.endswith(")")):
        return True
    return False


class SubtitleOverlay:
    """Nakładka z napisami: click-through, kolory, ramka, własna pozycja (X, Y), oryginał."""
    def __init__(self, master: tk.Tk, cfg: dict, on_pos_saved=None):
        self.cfg = cfg
        self.on_pos_saved = on_pos_saved
        bg = cfg.get("sub_bg_color", "#0B0E14")
        fg = cfg.get("sub_text_color", "#F9FAFB")

        self.win = tk.Toplevel(master)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=bg)
        self.win.withdraw()

        self.max_width = int(self.win.winfo_screenwidth() * 0.62)
        self.last_update = 0.0
        self.manual_hidden = False
        self.lines = deque(maxlen=max(1, int(cfg.get("history_lines", 2))))

        self.frame = tk.Frame(self.win, bg=bg, highlightbackground=ACCENT, highlightthickness=1)
        self.frame.pack()

        self.orig_label = tk.Label(
            self.frame, text="", font=("Segoe UI", 11, "italic"),
            fg="#9CA3AF", bg=bg, wraplength=self.max_width, justify="center", padx=20, pady=4,
        )

        self.label = tk.Label(
            self.frame, text="", font=("Segoe UI", int(cfg.get("font_size", 15)), "bold"),
            fg=fg, bg=bg, wraplength=self.max_width, justify="center", padx=20, pady=10,
        )
        self.label.pack()

        self.label.bind("<Button-1>", self._start_drag)
        self.label.bind("<B1-Motion>", self._on_drag)
        self.label.bind("<ButtonRelease-1>", self._end_drag)
        self.apply_settings(cfg)

    def apply_settings(self, cfg: dict):
        self.cfg = cfg
        bg = cfg.get("sub_bg_color", "#0B0E14")
        fg = cfg.get("sub_text_color", "#F9FAFB")
        border_w = 1 if cfg.get("sub_border", True) else 0

        self.win.attributes("-alpha", float(cfg.get("overlay_alpha", 0.84)))
        self.win.configure(bg=bg)
        self.frame.configure(bg=bg, highlightthickness=border_w, highlightbackground=ACCENT)
        fs = int(cfg.get("font_size", 15))
        self.label.config(font=("Segoe UI", fs, "bold"), fg=fg, bg=bg)
        self.orig_label.config(font=("Segoe UI", max(10, fs - 4), "italic"), bg=bg)
        new_max = max(1, int(cfg.get("history_lines", 2)))
        self.lines = deque(list(self.lines)[-new_max:], maxlen=new_max)
        self._set_click_through(bool(cfg.get("click_through", True)))
        if self.win.state() == "normal":
            self._reposition()

    def _set_click_through(self, enabled: bool):
        try:
            self.win.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.win.winfo_id())
            if not hwnd:
                return
            GWL_EXSTYLE = -20
            WS_EX_TRANSPARENT = 0x20
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = (style | WS_EX_TRANSPARENT) if enabled else (style & ~WS_EX_TRANSPARENT)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        except Exception:
            pass

    def show_text(self, text: str, replace_all: bool = False, original: str = ""):
        if replace_all:
            self.lines.clear()
        self.lines.append(text)
        self.label.config(text="\n".join(self.lines))

        if original and self.cfg.get("bilingual"):
            self.orig_label.config(text=original)
            if not self.orig_label.winfo_ismapped():
                self.orig_label.pack(before=self.label)
        else:
            if self.orig_label.winfo_ismapped():
                self.orig_label.pack_forget()

        self.last_update = time.time()
        if not self.manual_hidden:
            self.win.deiconify()
            self._reposition()
            self._set_click_through(bool(self.cfg.get("click_through", True)))

    def toggle_manual_hide(self):
        self.manual_hidden = not self.manual_hidden
        if self.manual_hidden:
            self.win.withdraw()
        elif self.lines:
            self.win.deiconify()
            self._reposition()

    def hide(self):
        self.lines.clear()
        if self.orig_label.winfo_ismapped():
            self.orig_label.pack_forget()
        self.win.withdraw()

    def check_timeout(self):
        hide_after = float(self.cfg.get("hide_after", 6))
        if self.win.state() == "normal" and (time.time() - self.last_update > hide_after):
            self.win.withdraw()

    def _reposition(self):
        self.win.update_idletasks()
        w = self.win.winfo_reqwidth()
        h = self.win.winfo_reqheight()
        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        pos = self.cfg.get("overlay_pos", "top")
        if pos == "custom" and self.cfg.get("custom_x") is not None and self.cfg.get("custom_y") is not None:
            x, y = int(self.cfg["custom_x"]), int(self.cfg["custom_y"])
        else:
            x = (sw - w) // 2
            y = 26 if pos == "top" else (sh - h - 75)
        self.win.geometry(f"+{x}+{y}")

    def _start_drag(self, event):
        self._drag_x, self._drag_y = event.x, event.y

    def _on_drag(self, event):
        x = self.win.winfo_x() + (event.x - self._drag_x)
        y = self.win.winfo_y() + (event.y - self._drag_y)
        self.win.geometry(f"+{x}+{y}")

    def _end_drag(self, _event):
        if self.on_pos_saved:
            self.on_pos_saved(self.win.winfo_x(), self.win.winfo_y())


class TranslationEngine:
    """Silnik tłumaczeń: obsługa folderu cpu_blas oraz pobranego gpu_runtime."""
    def __init__(self, cfg: dict, gpu_info: dict = None):
        self.cfg = dict(cfg)
        self.gpu_info = gpu_info or {"vendor": "CPU", "name": "", "url": None}
        self.context = deque(maxlen=3)
        self.last_transcript = ""
        self.context_lock = threading.Lock()
        self.session = requests.Session()
        self.gemini_client = None
        self.local_proc = None
        self.local_port = None

        if self.cfg["provider"] == "Gemini" and self.cfg["gemini_key"]:
            self.gemini_client = genai.Client(api_key=self.cfg["gemini_key"])
        elif self.cfg["provider"] == "Offline (Lokalny Whisper)":
            self._start_local_server(self.cfg["model"])

    def _resolve_runtime_dir(self) -> str:
        cpu_dir = os.path.join(RESOURCE_DIR, CPU_RUNTIME_DIR_NAME)
        use_gpu = bool(self.cfg.get("use_gpu", True))
        vendor = self.gpu_info.get("vendor", "CPU")
        if use_gpu and vendor in GPU_PACK_URLS and is_gpu_pack_ready(vendor):
            return GPU_PACKS_DIR
        return cpu_dir

    def _start_local_server(self, model_filename: str):
        runtime_dir = self._resolve_runtime_dir()
        exe_path = os.path.join(runtime_dir, "whisper-server.exe")
        if not os.path.exists(exe_path):
            fallback_dir = os.path.join(RESOURCE_DIR, CPU_RUNTIME_DIR_NAME)
            fallback_exe = os.path.join(fallback_dir, "whisper-server.exe")
            if os.path.exists(fallback_exe):
                runtime_dir, exe_path = fallback_dir, fallback_exe
            else:
                raise RuntimeError(f"Brak whisper-server.exe w folderze {CPU_RUNTIME_DIR_NAME}")

        model_path = find_model_path(model_filename, self.cfg.get("models_dir", DEFAULT_MODELS_DIR))
        if not model_path:
            raise RuntimeError(f"Brak modelu: {model_filename}")

        self.local_port = find_free_port()
        src_code = SOURCE_LANGUAGES.get(self.cfg.get("source_lang", "Auto"), "auto")
        threads = str(max(1, int(self.cfg.get("cpu_threads", 4))))

        cmd = [
            exe_path, "--host", "127.0.0.1", "--port", str(self.local_port),
            "-m", model_path, "-l", src_code, "-t", threads,
        ]
        if not self.cfg.get("use_gpu", True):
            cmd.append("--no-gpu")

        self.local_proc = subprocess.Popen(
            cmd, cwd=runtime_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        deadline = time.time() + 30.0
        while time.time() < deadline:
            if self.local_proc.poll() is not None:
                raise RuntimeError("whisper-server.exe zamknął się podczas startu")
            try:
                with socket.create_connection(("127.0.0.1", self.local_port), timeout=0.25):
                    return
            except OSError:
                time.sleep(0.2)

    def close(self):
        if self.local_proc and self.local_proc.poll() is None:
            try:
                self.local_proc.terminate()
            except Exception:
                pass
        self.local_proc = None
        try:
            self.session.close()
        except Exception:
            pass

    def _get_context_block(self) -> str:
        if not self.cfg.get("use_context"):
            return ""
        with self.context_lock:
            if not self.context:
                return ""
            return "Previous sentences for context:\n" + "\n".join(self.context) + "\n\n"

    def _push_context(self, translated: str, transcript: str = ""):
        with self.context_lock:
            self.context.append(translated)
            if transcript:
                self.last_transcript = transcript[-120:]

    def _translate_free(self, text: str, target_lang: str) -> str:
        code = FREE_LANG_MAP.get(target_lang.lower(), "pl")
        r = self.session.get(
            "https://translate.googleapis.com/translate_a/single",
            params={"client": "gtx", "sl": "auto", "tl": code, "dt": "t", "q": text},
            timeout=15,
        )
        r.raise_for_status()
        parts = r.json()[0]
        return "".join(p[0] for p in parts if p and p[0]).strip()

    def _translate_deepl(self, text: str, target_lang: str) -> str:
        key = self.cfg.get("deepl_key", "").strip()
        if not key:
            return text
        url = "https://api-free.deepl.com/v2/translate" if key.endswith(":fx") else "https://api.deepl.com/v2/translate"
        code = DEEPL_LANG_MAP.get(target_lang.lower(), "PL")
        r = self.session.post(
            url, headers={"Authorization": f"DeepL-Auth-Key {key}"},
            data={"text": text, "target_lang": code}, timeout=15,
        )
        r.raise_for_status()
        return r.json()["translations"][0]["text"].strip()

    def _translate_llm_chat(self, url: str, api_key: str, model: str, text: str, target_lang: str) -> str:
        ctx = self._get_context_block()
        r = self.session.post(
            url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model, "temperature": 0.2,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            f"Translate the user's text into {target_lang}. "
                            f"NEVER repeat the original language. Return ONLY the {target_lang} translation."
                        ),
                    },
                    {"role": "user", "content": f"{ctx}Text to translate: {text}"},
                ],
            },
            timeout=20,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()

    def process_audio(self, wav_bytes: bytes, target_lang: str) -> tuple[str, str]:
        provider = self.cfg["provider"]
        model = self.cfg["model"]
        transcript = ""

        if provider == "Gemini":
            ctx = self._get_context_block()
            prompt = (
                f"{ctx}Listen to the audio. Regardless of what language is spoken (e.g. Dutch, English, German, Polish), "
                f"you MUST translate the speech into {target_lang}. "
                f"NEVER output the original language and NEVER transcribe it. "
                f"Return ONLY the {target_lang} translation. "
                "If there is only music, noise, or no speech, return exactly: [CISZA]"
            )
            resp = self.gemini_client.models.generate_content(
                model=model,
                contents=[types.Part.from_bytes(data=wav_bytes, mime_type="audio/wav"), prompt],
            )
            result = (resp.text or "").strip()
            if "[CISZA]" in result:
                return "", ""

        elif provider == "Groq (Whisper + Llama)":
            key = self.cfg["groq_key"].strip()
            r = self.session.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {key}"},
                files={"file": ("audio.wav", wav_bytes, "audio/wav")},
                data={"model": model, "response_format": "json"},
                timeout=20,
            )
            r.raise_for_status()
            transcript = r.json().get("text", "").strip()
            if is_hallucination(transcript):
                return "", ""
            if self.cfg.get("use_deepl") and self.cfg.get("deepl_key"):
                result = self._translate_deepl(transcript, target_lang)
            else:
                result = self._translate_llm_chat(
                    "https://api.groq.com/openai/v1/chat/completions", key, "llama-3.3-70b-versatile", transcript, target_lang
                )

        elif provider == "OpenAI (Whisper + GPT)":
            key = self.cfg["openai_key"].strip()
            r = self.session.post(
                "https://api.openai.com/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {key}"},
                files={"file": ("audio.wav", wav_bytes, "audio/wav")},
                data={"model": model},
                timeout=20,
            )
            r.raise_for_status()
            transcript = r.json().get("text", "").strip()
            if is_hallucination(transcript):
                return "", ""
            if self.cfg.get("use_deepl") and self.cfg.get("deepl_key"):
                result = self._translate_deepl(transcript, target_lang)
            else:
                result = self._translate_llm_chat(
                    "https://api.openai.com/v1/chat/completions", key, "gpt-4o-mini", transcript, target_lang
                )

        elif provider == "Offline (Lokalny Whisper)":
            data = {"response_format": "json"}
            prompt_parts = []
            custom_p = (self.cfg.get("custom_prompt") or "").strip()
            if custom_p:
                prompt_parts.append(custom_p)
            if self.cfg.get("use_context") and self.last_transcript:
                prompt_parts.append(self.last_transcript)
            if prompt_parts:
                data["prompt"] = " ".join(prompt_parts)

            r = self.session.post(
                f"http://127.0.0.1:{self.local_port}/inference",
                files={"file": ("audio.wav", wav_bytes, "audio/wav")},
                data=data,
                timeout=90,
            )
            r.raise_for_status()
            transcript = r.json().get("text", "").strip()
            if is_hallucination(transcript):
                return "", ""
            if self.cfg.get("use_deepl") and self.cfg.get("deepl_key"):
                result = self._translate_deepl(transcript, target_lang)
            else:
                result = self._translate_free(transcript, target_lang)
        else:
            return "", ""

        if result:
            self._push_context(result, transcript)
        return result, transcript


class MoneyLiveTranslatorApp:
    def __init__(self):
        self.cfg = load_config()
        self.gpu_info = detect_gpu()
        self.root = ctk.CTk()
        self.root.title(f"{APP_NAME} {APP_VERSION}")
        self.root.geometry("820x560")
        self.root.minsize(740, 520)
        self.root.resizable(True, True)
        self.root.configure(fg_color=BG_MAIN)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close_window)

        self.pa = pyaudio.PyAudio()
        self.pa_lock = threading.Lock()
        self.cfg_lock = threading.Lock()

        self.overlay = SubtitleOverlay(self.root, self.cfg, on_pos_saved=self._on_overlay_dragged)
        self.ui_queue = queue.Queue()
        self.session_history = deque(maxlen=15)
        self.loopbacks, self.mics = [], []
        self.stop_event = None
        self.active_streams = []
        self.engine = None
        self.is_running = False
        self.is_starting = False
        self.is_downloading = False
        self.is_downloading_gpu = False
        self.dl_bar = None
        self.dl_btn = None
        self.dl_status_lbl = None
        self.gpu_dl_btn = None
        self.gpu_status_lbl = None
        self.model_desc_lbl = None
        self.history_box = None
        self.tray_icon = None
        self.app_alive = True
        self.main_container = None
        self.current_page = "audio"
        self.nav_buttons = {}
        self.pages = {}
        self._last_toggle_ts = 0.0

        self._build_ui()
        self._refresh_devices()
        self._setup_tray()
        self._start_hotkey_listener()
        self._poll_ui_queue()

    def t(self, key: str) -> str:
        lang = self.cfg.get("ui_lang", "Polski")
        return TRANSLATIONS.get(lang, TRANSLATIONS["Polski"]).get(key, key)

    def _toggle_btn_label(self) -> str:
        hk = self.cfg.get("hotkey_toggle", "F8")
        base = self.t("btn_stop") if self.is_running else self.t("btn_start")
        return f"{base} ({hk})"

    def _ready_status_text(self) -> str:
        hk_t = self.cfg.get("hotkey_toggle", "F8")
        hk_h = self.cfg.get("hotkey_hide", "F9")
        return f"{self.t('status_ready')} {hk_t} — Start/Stop  •  {hk_h} — {self.t('tab_subs')}"

    def _on_close_window(self):
        if self.cfg.get("close_to_tray", True):
            self._minimize_to_tray()
        else:
            self._quit_app()

    def _on_overlay_dragged(self, x: int, y: int):
        with self.cfg_lock:
            self.cfg["custom_x"] = x
            self.cfg["custom_y"] = y
            self.cfg["overlay_pos"] = "custom"
            save_config(self.cfg)
        if hasattr(self, "pos_var"):
            self.pos_var.set(self.t("pos_custom"))

    def _make_card(self, parent, title_key: str = None):
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        if title_key:
            ctk.CTkLabel(
                card, text=self.t(title_key), font=ctk.CTkFont("Segoe UI", 10, "bold"),
                text_color=TEXT_MUTED, anchor="w",
            ).pack(fill="x", padx=14, pady=(10, 6))
        return card

    def _build_ui(self, active_page: str = None):
        if active_page:
            self.current_page = active_page
        if self.main_container is not None:
            self.main_container.destroy()

        self.main_container = ctk.CTkFrame(self.root, fg_color=BG_MAIN)
        self.main_container.pack(fill="both", expand=True)
        self.main_container.columnconfigure(1, weight=1)
        self.main_container.rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self.main_container, width=195, fg_color=BG_SIDEBAR, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=14, pady=(16, 12))
        logo_img = load_or_create_logo((30, 30))
        self.ctk_logo = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(30, 30))
        ctk.CTkLabel(brand, image=self.ctk_logo, text="").pack(side="left", padx=(0, 8))

        title_col = ctk.CTkFrame(brand, fg_color="transparent")
        title_col.pack(side="left", fill="x")
        ctk.CTkLabel(title_col, text="MoneyLive", font=ctk.CTkFont("Segoe UI", 14, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(title_col, text=f"Translator v{APP_VERSION}", font=ctk.CTkFont("Segoe UI", 10), text_color=TEXT_MUTED).pack(anchor="w")

        self.live_badge = ctk.CTkLabel(
            sidebar,
            text=self.t("badge_live") if self.is_running else self.t("badge_idle"),
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=ACCENT if self.is_running else TEXT_MUTED,
            fg_color=BG_CARD, corner_radius=8, height=28,
        )
        self.live_badge.pack(fill="x", padx=14, pady=(0, 14))

        self.nav_buttons = {}
        nav_items = [
            ("audio", "🎙  " + self.t("tab_audio")),
            ("ai", "✨  " + self.t("tab_ai")),
            ("subs", "💬  " + self.t("tab_subs")),
            ("history", "🕒  " + self.t("tab_history")),
            ("settings", "⚙  " + self.t("tab_settings")),
        ]
        for key, label in nav_items:
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w", height=36, corner_radius=8,
                font=ctk.CTkFont("Segoe UI", 12, "bold"),
                fg_color="transparent", hover_color=BG_CARD, text_color=TEXT_MUTED,
                command=lambda k=key: self._select_page(k),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = btn

        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=12, pady=14)

        self.toggle_btn = ctk.CTkButton(
            bottom, text=self._toggle_btn_label(), height=38, corner_radius=10,
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            fg_color=DANGER if self.is_running else ACCENT,
            hover_color=DANGER_HOVER if self.is_running else ACCENT_HOVER,
            text_color="#FFFFFF" if self.is_running else "#062016",
            command=self._toggle,
        )
        self.toggle_btn.pack(fill="x", pady=(0, 8))

        sub_actions = ctk.CTkFrame(bottom, fg_color="transparent")
        sub_actions.pack(fill="x")
        ctk.CTkButton(
            sub_actions, text=self.t("btn_tray"), height=30, corner_radius=8,
            fg_color=BG_CARD, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR,
            font=ctk.CTkFont("Segoe UI", 11), command=self._minimize_to_tray,
        ).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(
            sub_actions, text="ℹ", width=34, height=30, corner_radius=8,
            fg_color=BG_CARD, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR,
            font=ctk.CTkFont("Segoe UI", 13, "bold"), command=self._open_about_window,
        ).pack(side="left", padx=(6, 0))

        right = ctk.CTkFrame(self.main_container, fg_color=BG_MAIN, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew", padx=20, pady=16)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        top_bar = ctk.CTkFrame(right, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.page_title_lbl = ctk.CTkLabel(top_bar, text="", font=ctk.CTkFont("Segoe UI", 18, "bold"), text_color=TEXT_PRIMARY)
        self.page_title_lbl.pack(side="left")

        self.status_label = ctk.CTkLabel(
            top_bar,
            text=self.t("status_listening") if self.is_running else self._ready_status_text(),
            font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED,
        )
        self.status_label.pack(side="right")

        content = ctk.CTkFrame(right, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        self.pages = {}
        for key in ("audio", "ai", "subs", "history", "settings"):
            frame = ctk.CTkFrame(content, fg_color="transparent")
            frame.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = frame

        self._build_page_audio(self.pages["audio"])
        self._build_page_ai(self.pages["ai"])
        self._build_page_subs(self.pages["subs"])
        self._build_page_history(self.pages["history"])
        self._build_page_settings(self.pages["settings"])

        self._select_page(self.current_page)

    def _select_page(self, page_key: str):
        self.current_page = page_key
        self.pages[page_key].tkraise()
        title_map = {
            "audio": self.t("tab_audio"), "ai": self.t("tab_ai"),
            "subs": self.t("tab_subs"), "history": self.t("tab_history"), "settings": self.t("tab_settings"),
        }
        self.page_title_lbl.configure(text=title_map.get(page_key, ""))
        for k, btn in self.nav_buttons.items():
            if k == page_key:
                btn.configure(fg_color=BG_CARD, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_MUTED)

    def _open_about_window(self):
        win = ctk.CTkToplevel(self.root)
        win.title(self.t("about_title"))
        win.geometry("480x450")
        win.resizable(True, True)
        win.configure(fg_color=BG_MAIN)
        win.attributes("-topmost", True)

        top = ctk.CTkFrame(win, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(14, 8))
        ctk.CTkLabel(top, text=f"{APP_NAME}  v{APP_VERSION}", font=ctk.CTkFont("Segoe UI", 17, "bold"), text_color=ACCENT).pack(anchor="w")
        ctk.CTkLabel(top, text=f"by {APP_PUBLISHER}  •  {self.cfg['provider']} ({self.cfg['model']})", font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(anchor="w")

        box = ctk.CTkTextbox(win, fg_color=BG_CARD, border_width=1, border_color=BORDER_COLOR, font=ctk.CTkFont("Segoe UI", 11), wrap="word")
        box.pack(fill="both", expand=True, padx=18, pady=(4, 10))
        box.insert("1.0", CHANGELOG_TEXT)
        box.configure(state="disabled")

        btns = ctk.CTkFrame(win, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=(0, 14))
        ctk.CTkButton(btns, text="Folder danych", width=115, fg_color=BG_CARD, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=lambda: self._open_dir(DATA_DIR)).pack(side="left")
        ctk.CTkButton(btns, text="Crash logi", width=105, fg_color=BG_CARD, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=lambda: self._open_dir(self.cfg["crash_dir"])).pack(side="left", padx=(8, 0))
        ctk.CTkButton(btns, text="OK", width=80, fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#062016", font=ctk.CTkFont("Segoe UI", 12, "bold"), command=win.destroy).pack(side="right")

    # ================= STRONA 1: DŹWIĘK =================
    def _build_page_audio(self, parent):
        c1 = self._make_card(parent, "sec_sys_audio")
        c1.pack(fill="x", pady=(0, 10))

        r1 = ctk.CTkFrame(c1, fg_color="transparent")
        r1.pack(fill="x", padx=14, pady=(0, 12))
        self.device_var = ctk.StringVar(value=self.cfg["device_name"])
        self.device_combo = ctk.CTkComboBox(r1, variable=self.device_var, state="readonly", fg_color=BG_INPUT, border_color=BORDER_COLOR, command=lambda _: self._save_ui())
        self.device_combo.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(r1, text="↻", width=34, fg_color=BG_INPUT, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=self._refresh_devices).pack(side="left", padx=(6, 12))
        ctk.CTkLabel(r1, text=self.t("translate_to"), font=ctk.CTkFont("Segoe UI", 12), text_color=TEXT_MUTED).pack(side="left", padx=(0, 8))
        self.lang_var = ctk.StringVar(value=self.cfg["language"])
        ctk.CTkComboBox(r1, variable=self.lang_var, width=125, fg_color=BG_INPUT, border_color=BORDER_COLOR, values=TARGET_LANGUAGES, command=lambda _: self._save_ui()).pack(side="left")

        c2 = self._make_card(parent, "sec_vad")
        c2.pack(fill="x", pady=(0, 10))

        grid2 = ctk.CTkFrame(c2, fg_color="transparent")
        grid2.pack(fill="x", padx=14, pady=(0, 8))
        grid2.columnconfigure(0, weight=1)
        grid2.columnconfigure(1, weight=1)

        left_vad = ctk.CTkFrame(grid2, fg_color="transparent")
        left_vad.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        rms_top = ctk.CTkFrame(left_vad, fg_color="transparent")
        rms_top.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(rms_top, text=self.t("sensitivity"), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
        self.rms_label = ctk.CTkLabel(rms_top, text=f"{self.t('level')}: 0 • {self.t('threshold')}: {self.cfg['threshold']}", font=ctk.CTkFont("Segoe UI", 11))
        self.rms_label.pack(side="right")

        self.rms_bar = ctk.CTkProgressBar(left_vad, height=5, fg_color=BG_INPUT, progress_color=ACCENT)
        self.rms_bar.set(0)
        self.rms_bar.pack(fill="x", pady=(0, 4))

        self.threshold_var = ctk.IntVar(value=int(self.cfg["threshold"]))
        ctk.CTkSlider(
            left_vad, from_=10, to=600, variable=self.threshold_var,
            button_color=ACCENT, button_hover_color=ACCENT_HOVER, progress_color=ACCENT, fg_color=BG_INPUT,
            command=lambda v: (self.rms_label.configure(text=f"{self.t('level')}: -- • {self.t('threshold')}: {int(v)}"), self._save_ui()),
        ).pack(fill="x")

        right_vad = ctk.CTkFrame(grid2, fg_color="transparent")
        right_vad.grid(row=0, column=1, sticky="ew", padx=(12, 0))
        vad_top = ctk.CTkFrame(right_vad, fg_color="transparent")
        vad_top.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(vad_top, text=self.t("vad_pause"), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
        self.vad_var = ctk.DoubleVar(value=float(self.cfg.get("vad_silence", 0.7)))
        vad_lbl = ctk.CTkLabel(vad_top, text=f"{self.vad_var.get():.1f} s", font=ctk.CTkFont("Segoe UI", 11, "bold"), text_color=ACCENT)
        vad_lbl.pack(side="right")
        ctk.CTkSlider(
            right_vad, from_=0.4, to=1.6, variable=self.vad_var,
            button_color=ACCENT, progress_color=ACCENT, fg_color=BG_INPUT,
            command=lambda v: (vad_lbl.configure(text=f"{float(v):.1f} s"), self._save_ui()),
        ).pack(fill="x")

        self.norm_var = ctk.BooleanVar(value=bool(self.cfg.get("normalize_audio", True)))
        ctk.CTkSwitch(c2, text=self.t("normalize_audio"), variable=self.norm_var, progress_color=ACCENT, command=self._save_ui).pack(anchor="w", padx=14, pady=(2, 12))

        c3 = self._make_card(parent, "sec_mic")
        c3.pack(fill="x")

        mic_top = ctk.CTkFrame(c3, fg_color="transparent")
        mic_top.pack(fill="x", padx=14, pady=(0, 8))
        self.mic_enabled_var = ctk.BooleanVar(value=bool(self.cfg["mic_enabled"]))
        ctk.CTkSwitch(mic_top, text=self.t("mic_toggle"), variable=self.mic_enabled_var, progress_color=ACCENT, command=self._save_ui).pack(side="left")

        self.ptt_key_var = ctk.StringVar(value=self.cfg.get("ptt_key", "V"))
        ctk.CTkComboBox(mic_top, variable=self.ptt_key_var, state="readonly", width=85, values=list(HOTKEY_MAP.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=lambda _: self._save_ui()).pack(side="right")
        self.ptt_enabled_var = ctk.BooleanVar(value=bool(self.cfg.get("ptt_enabled", False)))
        ctk.CTkSwitch(mic_top, text=self.t("ptt_toggle"), variable=self.ptt_enabled_var, progress_color=ACCENT, command=self._save_ui).pack(side="right", padx=(0, 8))

        mic_row = ctk.CTkFrame(c3, fg_color="transparent")
        mic_row.pack(fill="x", padx=14, pady=(0, 12))
        self.mic_var = ctk.StringVar(value=self.cfg["mic_name"])
        self.mic_combo = ctk.CTkComboBox(mic_row, variable=self.mic_var, state="readonly", fg_color=BG_INPUT, border_color=BORDER_COLOR, command=lambda _: self._save_ui())
        self.mic_combo.pack(side="left", fill="x", expand=True)
        self.mic_lang_var = ctk.StringVar(value=self.cfg["mic_language"])
        ctk.CTkComboBox(mic_row, variable=self.mic_lang_var, width=125, fg_color=BG_INPUT, border_color=BORDER_COLOR, values=TARGET_LANGUAGES, command=lambda _: self._save_ui()).pack(side="left", padx=(8, 0))

    # ================= STRONA 2: AI =================
    def _build_page_ai(self, parent):
        c1 = self._make_card(parent, "sec_engine")
        c1.pack(fill="x", pady=(0, 8))

        row = ctk.CTkFrame(c1, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(0, 6))
        row.columnconfigure(0, weight=1)
        row.columnconfigure(1, weight=1)
        row.columnconfigure(2, weight=0)

        self.provider_var = ctk.StringVar(value=self.cfg["provider"])
        ctk.CTkComboBox(row, variable=self.provider_var, state="readonly", values=list(PROVIDERS.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=self._on_provider_change).grid(row=0, column=0, sticky="ew")

        self.model_var = ctk.StringVar(value=self.cfg["model"])
        self.model_combo = ctk.CTkComboBox(row, variable=self.model_var, values=PROVIDERS.get(self.cfg["provider"], []), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=self._on_model_change)
        self.model_combo.grid(row=0, column=1, sticky="ew", padx=(8, 8))

        self.source_lang_var = ctk.StringVar(value=self.cfg.get("source_lang", "Auto"))
        ctk.CTkComboBox(row, variable=self.source_lang_var, state="readonly", width=115, values=list(SOURCE_LANGUAGES.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=lambda _: self._save_ui()).grid(row=0, column=2, sticky="e")

        self.model_desc_lbl = ctk.CTkLabel(
            c1, text="", font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED,
            fg_color=BG_INPUT, corner_radius=8, justify="left", anchor="w", padx=10, pady=5,
        )
        self.model_desc_lbl.pack(fill="x", padx=14, pady=(0, 10))
        self._update_model_desc()

        c2 = self._make_card(parent, "sec_config")
        c2.pack(fill="x", pady=(0, 8))

        self.keys_frame = ctk.CTkFrame(c2, fg_color="transparent")
        self.keys_frame.pack(fill="x", padx=14, pady=(0, 8))

        self.gemini_key_var = ctk.StringVar(value=self.cfg.get("gemini_key", ""))
        self.groq_key_var = ctk.StringVar(value=self.cfg.get("groq_key", ""))
        self.openai_key_var = ctk.StringVar(value=self.cfg.get("openai_key", ""))
        self.deepl_key_var = ctk.StringVar(value=self.cfg.get("deepl_key", ""))
        self.cpu_threads_var = ctk.IntVar(value=int(self.cfg.get("cpu_threads", 4)))
        self.use_gpu_var = ctk.BooleanVar(value=bool(self.cfg.get("use_gpu", True)))
        self.custom_prompt_var = ctk.StringVar(value=self.cfg.get("custom_prompt", ""))

        self._render_key_fields()

        opts = ctk.CTkFrame(parent, fg_color="transparent")
        opts.pack(fill="x")
        self.use_context_var = ctk.BooleanVar(value=bool(self.cfg["use_context"]))
        ctk.CTkSwitch(opts, text=self.t("remember_ctx"), variable=self.use_context_var, progress_color=ACCENT, command=self._save_ui).pack(side="left")
        self.use_deepl_var = ctk.BooleanVar(value=bool(self.cfg["use_deepl"]))
        ctk.CTkSwitch(opts, text=self.t("use_deepl"), variable=self.use_deepl_var, progress_color=ACCENT, command=self._save_ui).pack(side="left", padx=(18, 0))
        ctk.CTkButton(
            opts, text=self.t("test_conn"), width=140, height=30, fg_color=BG_CARD, hover_color=BORDER_COLOR,
            border_width=1, border_color=BORDER_COLOR, command=self._test_connection,
        ).pack(side="right")

    def _update_model_desc(self):
        if not self.model_desc_lbl or not self.model_desc_lbl.winfo_exists():
            return
        lang = self.cfg.get("ui_lang", "Polski")
        descs = MODEL_DESCRIPTIONS.get(lang, MODEL_DESCRIPTIONS["Polski"])
        self.model_desc_lbl.configure(text=descs.get(self.model_var.get().strip(), ""))

    def _render_key_fields(self):
        for w in self.keys_frame.winfo_children():
            w.destroy()
        self.dl_bar = None
        self.dl_btn = None
        self.dl_status_lbl = None
        self.gpu_dl_btn = None
        self.gpu_status_lbl = None

        prov = self.provider_var.get()

        def add_key_with_link(parent_f, label_key: str, cfg_key: str, var: ctk.StringVar):
            top = ctk.CTkFrame(parent_f, fg_color="transparent")
            top.pack(fill="x", pady=(2, 2))
            ctk.CTkLabel(top, text=self.t(label_key), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
            url = API_KEY_URLS.get(cfg_key)
            if url:
                ctk.CTkButton(
                    top, text=self.t("get_key"), width=85, height=18, fg_color="transparent",
                    hover_color=BORDER_COLOR, text_color=ACCENT, font=ctk.CTkFont("Segoe UI", 11, underline=True),
                    command=lambda u=url: webbrowser.open(u),
                ).pack(side="right")
            entry = ctk.CTkEntry(parent_f, textvariable=var, show="•", height=28, fg_color=BG_INPUT, border_color=BORDER_COLOR)
            entry.pack(fill="x", pady=(0, 6))
            entry.bind("<FocusOut>", lambda _: self._save_ui())

        if prov == "Gemini":
            add_key_with_link(self.keys_frame, "key_gemini", "gemini_key", self.gemini_key_var)
        elif prov.startswith("Groq"):
            add_key_with_link(self.keys_frame, "key_groq", "groq_key", self.groq_key_var)
            add_key_with_link(self.keys_frame, "key_deepl", "deepl_key", self.deepl_key_var)
        elif prov.startswith("OpenAI"):
            add_key_with_link(self.keys_frame, "key_openai", "openai_key", self.openai_key_var)
            add_key_with_link(self.keys_frame, "key_deepl", "deepl_key", self.deepl_key_var)
        else:
            model_name = self.model_var.get().strip()
            m_path = find_model_path(model_name, self.cfg.get("models_dir", DEFAULT_MODELS_DIR))
            exists = m_path is not None
            size_txt = f" ({os.path.getsize(m_path) / (1024*1024):.0f} MB)" if exists else ""

            dl_box = ctk.CTkFrame(self.keys_frame, fg_color=BG_INPUT, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
            dl_box.pack(fill="x", pady=(0, 6))
            top = ctk.CTkFrame(dl_box, fg_color="transparent")
            top.pack(fill="x", padx=10, pady=5)

            self.dl_status_lbl = ctk.CTkLabel(
                top, text=(self.t("model_ready") + size_txt) if exists else self.t("model_missing"),
                font=ctk.CTkFont("Segoe UI", 11, "bold" if exists else "normal"),
                text_color=ACCENT if exists else TEXT_MUTED,
            )
            self.dl_status_lbl.pack(side="left")

            if exists:
                ctk.CTkButton(
                    top, text=f"🗑 {self.t('btn_delete')}", width=82, height=24,
                    fg_color=BG_CARD, hover_color=DANGER, border_width=1, border_color=BORDER_COLOR,
                    font=ctk.CTkFont("Segoe UI", 11), command=lambda p=m_path: self._delete_model(p),
                ).pack(side="right")
            elif model_name in MODEL_URLS:
                self.dl_btn = ctk.CTkButton(
                    top, text=self.t("btn_download"), width=100, height=24,
                    fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#062016",
                    font=ctk.CTkFont("Segoe UI", 11, "bold"), command=lambda m=model_name: self._start_model_download(m),
                )
                self.dl_btn.pack(side="right")
                self.dl_bar = ctk.CTkProgressBar(dl_box, height=4, fg_color=BG_CARD, progress_color=ACCENT)
                self.dl_bar.set(0)
                self.dl_bar.pack(fill="x", padx=10, pady=(0, 5))

            g = ctk.CTkFrame(self.keys_frame, fg_color="transparent")
            g.pack(fill="x")
            g.columnconfigure(0, weight=1)
            g.columnconfigure(1, weight=1)

            col_l = ctk.CTkFrame(g, fg_color="transparent")
            col_l.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            cpu_top = ctk.CTkFrame(col_l, fg_color="transparent")
            cpu_top.pack(fill="x")
            ctk.CTkLabel(cpu_top, text=self.t("cpu_threads"), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
            cpu_lbl = ctk.CTkLabel(cpu_top, text=f"{self.cpu_threads_var.get()}", font=ctk.CTkFont("Segoe UI", 11, "bold"), text_color=ACCENT)
            cpu_lbl.pack(side="right")
            max_cores = max(2, os.cpu_count() or 8)
            ctk.CTkSlider(
                col_l, from_=1, to=max_cores, variable=self.cpu_threads_var,
                button_color=ACCENT, progress_color=ACCENT, fg_color=BG_INPUT,
                command=lambda v: (cpu_lbl.configure(text=f"{int(round(float(v)))}"), self._save_ui()),
            ).pack(fill="x", pady=(2, 6))

            ctk.CTkLabel(col_l, text=self.t("custom_prompt"), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(anchor="w", pady=(0, 2))
            p_entry = ctk.CTkEntry(col_l, textvariable=self.custom_prompt_var, placeholder_text="np. Valorant, AWP, smoke...", height=28, fg_color=BG_INPUT, border_color=BORDER_COLOR)
            p_entry.pack(fill="x")
            p_entry.bind("<FocusOut>", lambda _: self._save_ui())

            col_r = ctk.CTkFrame(g, fg_color="transparent")
            col_r.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
            ctk.CTkSwitch(col_r, text=self.t("use_gpu"), variable=self.use_gpu_var, progress_color=ACCENT, command=self._save_ui).pack(anchor="w", pady=(2, 4))

            vendor = self.gpu_info.get("vendor", "CPU")
            gpu_name = self.gpu_info.get("name", "")
            gpu_txt = f"{self.t('gpu_detected')} {gpu_name}" if gpu_name else self.t("gpu_none")
            self.gpu_status_lbl = ctk.CTkLabel(
                col_r, text=gpu_txt, font=ctk.CTkFont("Segoe UI", 10), text_color=ACCENT if vendor in GPU_PACK_URLS else TEXT_MUTED,
                anchor="w", justify="left", wraplength=240,
            )
            self.gpu_status_lbl.pack(anchor="w", pady=(0, 4))

            if vendor in GPU_PACK_URLS:
                pack_ready = is_gpu_pack_ready(vendor)
                self.gpu_dl_btn = ctk.CTkButton(
                    col_r,
                    text=self.t("gpu_pack_ready") if pack_ready else f"{self.t('btn_dl_gpu')} ({vendor})",
                    height=24,
                    fg_color=BG_INPUT if pack_ready else ACCENT,
                    hover_color=BORDER_COLOR if pack_ready else ACCENT_HOVER,
                    text_color=ACCENT if pack_ready else "#062016",
                    border_width=1, border_color=ACCENT if pack_ready else BORDER_COLOR,
                    font=ctk.CTkFont("Segoe UI", 10, "bold"),
                    command=lambda v=vendor: self._start_gpu_pack_download(v),
                )
                self.gpu_dl_btn.pack(fill="x", pady=(0, 4))

            add_key_with_link(col_r, "key_deepl", "deepl_key", self.deepl_key_var)

    def _start_gpu_pack_download(self, vendor: str):
        if self.is_downloading_gpu:
            return
        self.is_downloading_gpu = True
        if self.gpu_dl_btn and self.gpu_dl_btn.winfo_exists():
            self.gpu_dl_btn.configure(state="disabled", text=self.t("gpu_downloading"))

        def worker():
            ok, err = download_and_extract_gpu_pack(vendor, lambda: not self.app_alive)
            if ok:
                self.ui_queue.put(("gpu_dl_done", (True, self.t("gpu_dl_done"))))
            else:
                self.ui_queue.put(("gpu_dl_done", (False, f"{self.t('gpu_dl_err')}: {err}")))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_model(self, path: str):
        try:
            if os.path.exists(path):
                os.remove(path)
            self.status_label.configure(text=self.t("del_done"))
        except Exception as e:
            self.status_label.configure(text=f"{self.t('err_ai')}: {e}")
        self._render_key_fields()

    def _start_model_download(self, model_name: str):
        if self.is_downloading:
            return
        url = MODEL_URLS.get(model_name)
        if not url:
            return
        self.is_downloading = True
        if self.dl_btn and self.dl_btn.winfo_exists():
            self.dl_btn.configure(state="disabled", text=self.t("dl_downloading"))

        target_dir = self.cfg.get("models_dir") or DEFAULT_MODELS_DIR
        os.makedirs(target_dir, exist_ok=True)

        def worker():
            dest = os.path.join(target_dir, model_name)
            part = dest + ".part"
            try:
                with requests.get(url, stream=True, timeout=30) as r:
                    r.raise_for_status()
                    total = int(r.headers.get("content-length", 0))
                    downloaded = 0
                    last_ui = 0.0
                    with open(part, "wb") as f:
                        for chunk in r.iter_content(chunk_size=1024 * 256):
                            if not self.app_alive:
                                return
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)
                                now = time.time()
                                if total > 0 and (now - last_ui >= 0.15):
                                    pct = downloaded / total
                                    mb_done = downloaded / (1024 * 1024)
                                    mb_tot = total / (1024 * 1024)
                                    self.ui_queue.put(("dl_progress", (pct, f"{int(pct*100)}% ({mb_done:.0f}/{mb_tot:.0f} MB)")))
                                    last_ui = now
                os.replace(part, dest)
                self.ui_queue.put(("dl_done", (True, self.t("dl_done"))))
            except Exception as e:
                try:
                    if os.path.exists(part):
                        os.remove(part)
                except Exception:
                    pass
                self.ui_queue.put(("dl_done", (False, f"{self.t('dl_error')}: {str(e)[:45]}")))

        threading.Thread(target=worker, daemon=True).start()

    def _test_connection(self):
        self._save_ui()
        prov = self.cfg["provider"]
        self.status_label.configure(text="Testowanie...")

        def worker():
            try:
                if prov == "Gemini":
                    if not self.cfg["gemini_key"]:
                        raise RuntimeError("Brak klucza Gemini")
                    c = genai.Client(api_key=self.cfg["gemini_key"])
                    c.models.get(model=self.cfg["model"])
                elif prov.startswith("Groq"):
                    r = requests.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {self.cfg['groq_key']}"}, timeout=8)
                    r.raise_for_status()
                elif prov.startswith("OpenAI"):
                    r = requests.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {self.cfg['openai_key']}"}, timeout=8)
                    r.raise_for_status()
                else:
                    if not find_model_path(self.cfg["model"], self.cfg.get("models_dir", DEFAULT_MODELS_DIR)):
                        raise RuntimeError("Brak pobranego modelu")
                    r = requests.get("https://translate.googleapis.com/translate_a/single", params={"client": "gtx", "sl": "en", "tl": "pl", "dt": "t", "q": "ok"}, timeout=8)
                    r.raise_for_status()
                self.ui_queue.put(("status", self.t("test_ok")))
            except Exception as e:
                self.ui_queue.put(("status", f"{self.t('test_fail')}: {str(e)[:50]}"))

        threading.Thread(target=worker, daemon=True).start()

    # ================= STRONA 3: NAPISY =================
    def _build_page_subs(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)

        c1 = self._make_card(parent, "sec_dims")
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        def add_slider(card, title, var, frm, to, fmt):
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=14, pady=(4, 2))
            ctk.CTkLabel(top, text=title, font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
            lbl = ctk.CTkLabel(top, text=fmt(var.get()), font=ctk.CTkFont("Segoe UI", 11, "bold"), text_color=ACCENT)
            lbl.pack(side="right")
            ctk.CTkSlider(
                card, from_=frm, to=to, variable=var, button_color=ACCENT, progress_color=ACCENT, fg_color=BG_INPUT,
                command=lambda v: (lbl.configure(text=fmt(v)), self._save_ui(), self.overlay.apply_settings(self.cfg)),
            ).pack(fill="x", padx=14, pady=(0, 10))

        self.font_size_var = ctk.IntVar(value=int(self.cfg["font_size"]))
        add_slider(c1, self.t("font"), self.font_size_var, 11, 28, lambda v: f"{int(v)} px")

        self.alpha_var = ctk.DoubleVar(value=float(self.cfg["overlay_alpha"]))
        add_slider(c1, self.t("opacity"), self.alpha_var, 0.3, 1.0, lambda v: f"{int(float(v)*100)}%")

        self.history_var = ctk.IntVar(value=int(self.cfg["history_lines"]))
        add_slider(c1, self.t("lines"), self.history_var, 1, 3, lambda v: f"{int(round(float(v)))}")

        self.hide_after_var = ctk.IntVar(value=int(self.cfg.get("hide_after", 6)))
        add_slider(c1, self.t("hide_after"), self.hide_after_var, 2, 15, lambda v: f"{int(v)} s")

        c2 = self._make_card(parent, "sec_style")
        c2.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(c2, text=self.t("position"), font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(anchor="w", padx=14, pady=(4, 4))
        top_lbl, bot_lbl, cus_lbl = self.t("pos_top"), self.t("pos_bottom"), self.t("pos_custom")
        cur_p = self.cfg.get("overlay_pos", "top")
        init_pos = top_lbl if cur_p == "top" else (bot_lbl if cur_p == "bottom" else cus_lbl)
        self.pos_var = ctk.StringVar(value=init_pos)
        ctk.CTkSegmentedButton(
            c2, values=[top_lbl, bot_lbl, cus_lbl], variable=self.pos_var, selected_color=ACCENT,
            command=lambda _: (self._save_ui(), self.overlay.apply_settings(self.cfg)),
        ).pack(fill="x", padx=14, pady=(0, 12))

        color_row = ctk.CTkFrame(c2, fg_color="transparent")
        color_row.pack(fill="x", padx=14, pady=(0, 12))
        self.text_color_btn = ctk.CTkButton(
            color_row, text=self.t("text_color"), height=30, fg_color=BG_INPUT, hover_color=BORDER_COLOR,
            border_width=2, border_color=self.cfg.get("sub_text_color", "#F9FAFB"),
            command=lambda: self._pick_color("sub_text_color", self.text_color_btn),
        )
        self.text_color_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.bg_color_btn = ctk.CTkButton(
            color_row, text=self.t("bg_color"), height=30, fg_color=self.cfg.get("sub_bg_color", "#0B0E14"),
            hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR,
            command=lambda: self._pick_color("sub_bg_color", self.bg_color_btn),
        )
        self.bg_color_btn.pack(side="left", fill="x", expand=True, padx=(6, 0))

        self.border_var = ctk.BooleanVar(value=bool(self.cfg.get("sub_border", True)))
        ctk.CTkSwitch(c2, text=self.t("show_border"), variable=self.border_var, progress_color=ACCENT, command=lambda: (self._save_ui(), self.overlay.apply_settings(self.cfg))).pack(anchor="w", padx=14, pady=(0, 8))

        self.click_through_var = ctk.BooleanVar(value=bool(self.cfg["click_through"]))
        ctk.CTkSwitch(c2, text=self.t("click_through"), variable=self.click_through_var, progress_color=ACCENT, command=lambda: (self._save_ui(), self.overlay.apply_settings(self.cfg))).pack(anchor="w", padx=14, pady=(0, 8))

        self.bilingual_var = ctk.BooleanVar(value=bool(self.cfg.get("bilingual", False)))
        ctk.CTkSwitch(c2, text=self.t("bilingual"), variable=self.bilingual_var, progress_color=ACCENT, command=lambda: (self._save_ui(), self.overlay.apply_settings(self.cfg))).pack(anchor="w", padx=14, pady=(0, 14))

        ctk.CTkButton(
            c2, text=self.t("test_subs"), height=32, fg_color=BG_INPUT, hover_color=BORDER_COLOR,
            border_width=1, border_color=ACCENT, text_color=ACCENT, font=ctk.CTkFont("Segoe UI", 12, "bold"),
            command=lambda: self.overlay.show_text(self.t("test_sample"), replace_all=True, original="Sample original text"),
        ).pack(fill="x", padx=14, pady=(0, 14))

    def _pick_color(self, cfg_key: str, btn: ctk.CTkButton):
        current = self.cfg.get(cfg_key, "#FFFFFF")
        chosen = colorchooser.askcolor(color=current, parent=self.root)[1]
        if chosen:
            with self.cfg_lock:
                self.cfg[cfg_key] = chosen
                save_config(self.cfg)
            if cfg_key == "sub_text_color":
                btn.configure(border_color=chosen)
            else:
                btn.configure(fg_color=chosen)
            self.overlay.apply_settings(self.cfg)

    # ================= STRONA 4: HISTORIA =================
    def _build_page_history(self, parent):
        self.history_box = ctk.CTkTextbox(parent, fg_color=BG_CARD, border_width=1, border_color=BORDER_COLOR, corner_radius=12, font=ctk.CTkFont("Segoe UI", 12), wrap="word")
        self.history_box.pack(fill="both", expand=True, pady=(0, 10))
        self._refresh_history_box()

        btns = ctk.CTkFrame(parent, fg_color="transparent")
        btns.pack(fill="x")
        ctk.CTkButton(btns, text=self.t("btn_copy"), width=130, height=32, fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#062016", font=ctk.CTkFont("Segoe UI", 12, "bold"), command=self._copy_history).pack(side="left")
        ctk.CTkButton(btns, text=self.t("btn_clear"), width=100, height=32, fg_color=BG_CARD, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=self._clear_history).pack(side="right")

    def _refresh_history_box(self):
        if not self.history_box or not self.history_box.winfo_exists():
            return
        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", "end")
        if self.session_history:
            self.history_box.insert("1.0", "\n\n".join(self.session_history))
            self.history_box.see("end")
        else:
            self.history_box.insert("1.0", self.t("hist_empty"))
        self.history_box.configure(state="disabled")

    def _copy_history(self):
        if not self.session_history:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(self.session_history))
        self.status_label.configure(text=self.t("copied"))

    def _clear_history(self):
        self.session_history.clear()
        self._refresh_history_box()

    # ================= STRONA 5: USTAWIENIA =================
    def _build_page_settings(self, parent):
        c1 = self._make_card(parent, "sec_general")
        c1.pack(fill="x", pady=(0, 10))

        g = ctk.CTkFrame(c1, fg_color="transparent")
        g.pack(fill="x", padx=14, pady=(0, 12))
        g.columnconfigure(0, weight=1)
        g.columnconfigure(1, weight=1)

        col_l = ctk.CTkFrame(g, fg_color="transparent")
        col_l.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        r_lang = ctk.CTkFrame(col_l, fg_color="transparent")
        r_lang.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(r_lang, text=self.t("app_lang"), font=ctk.CTkFont("Segoe UI", 12)).pack(side="left")
        self.ui_lang_var = ctk.StringVar(value=self.cfg["ui_lang"])
        ctk.CTkComboBox(r_lang, variable=self.ui_lang_var, state="readonly", width=120, values=list(TRANSLATIONS.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=self._on_ui_lang_change).pack(side="right")

        r_hk1 = ctk.CTkFrame(col_l, fg_color="transparent")
        r_hk1.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(r_hk1, text=self.t("hk_toggle"), font=ctk.CTkFont("Segoe UI", 12)).pack(side="left")
        self.hk_toggle_var = ctk.StringVar(value=self.cfg.get("hotkey_toggle", "F8"))
        ctk.CTkComboBox(r_hk1, variable=self.hk_toggle_var, state="readonly", width=120, values=list(HOTKEY_MAP.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=self._on_hotkey_change).pack(side="right")

        r_hk2 = ctk.CTkFrame(col_l, fg_color="transparent")
        r_hk2.pack(fill="x")
        ctk.CTkLabel(r_hk2, text=self.t("hk_hide"), font=ctk.CTkFont("Segoe UI", 12)).pack(side="left")
        self.hk_hide_var = ctk.StringVar(value=self.cfg.get("hotkey_hide", "F9"))
        ctk.CTkComboBox(r_hk2, variable=self.hk_hide_var, state="readonly", width=120, values=list(HOTKEY_MAP.keys()), fg_color=BG_INPUT, border_color=BORDER_COLOR, command=self._on_hotkey_change).pack(side="right")

        col_r = ctk.CTkFrame(g, fg_color="transparent")
        col_r.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        self.close_to_tray_var = ctk.BooleanVar(value=bool(self.cfg.get("close_to_tray", True)))
        ctk.CTkSwitch(col_r, text=self.t("close_to_tray"), variable=self.close_to_tray_var, progress_color=ACCENT, command=self._save_ui).pack(anchor="w", pady=(2, 10))

        self.save_logs_var = ctk.BooleanVar(value=bool(self.cfg["save_logs"]))
        ctk.CTkSwitch(col_r, text=self.t("save_logs"), variable=self.save_logs_var, progress_color=ACCENT, command=self._save_ui).pack(anchor="w", pady=(0, 10))

        self.autostart_var = ctk.BooleanVar(value=bool(self.cfg["autostart"]))
        ctk.CTkSwitch(col_r, text=self.t("autostart"), variable=self.autostart_var, progress_color=ACCENT, command=lambda: (set_windows_autostart(self.autostart_var.get()), self._save_ui())).pack(anchor="w")

        c2 = self._make_card(parent, "sec_dirs")
        c2.pack(fill="x", pady=(0, 10))

        def add_dir_row(title_key: str, cfg_key: str, default_dir: str):
            row = ctk.CTkFrame(c2, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=(0, 8))
            ctk.CTkLabel(row, text=self.t(title_key), width=115, anchor="w", font=ctk.CTkFont("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
            var = ctk.StringVar(value=self.cfg.get(cfg_key, default_dir))
            ctk.CTkEntry(row, textvariable=var, state="readonly", height=28, fg_color=BG_INPUT, border_color=BORDER_COLOR, text_color=TEXT_MUTED).pack(side="left", fill="x", expand=True)
            ctk.CTkButton(row, text=self.t("choose_folder"), width=60, height=28, fg_color=BG_INPUT, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=lambda: self._choose_dir(var, cfg_key)).pack(side="left", padx=(6, 0))
            ctk.CTkButton(row, text=self.t("open_folder"), width=60, height=28, fg_color=BG_INPUT, hover_color=BORDER_COLOR, border_width=1, border_color=BORDER_COLOR, command=lambda: self._open_dir(var.get() or default_dir)).pack(side="left", padx=(6, 0))
            return var

        self.log_dir_var = add_dir_row("dir_logs", "log_dir", DEFAULT_LOG_DIR)
        self.crash_dir_var = add_dir_row("dir_crash", "crash_dir", DEFAULT_CRASH_DIR)
        self.models_dir_var = add_dir_row("dir_models", "models_dir", DEFAULT_MODELS_DIR)
        ctk.CTkFrame(c2, height=4, fg_color="transparent").pack()

        ctk.CTkButton(
            parent, text=self.t("reset_cfg"), width=160, height=30, fg_color=BG_CARD, hover_color=DANGER,
            border_width=1, border_color=BORDER_COLOR, command=self._reset_defaults,
        ).pack(anchor="e")

    def _choose_dir(self, var: ctk.StringVar, cfg_key: str):
        folder = filedialog.askdirectory(initialdir=var.get() or DATA_DIR)
        if folder:
            var.set(folder)
            self._save_ui()
            if cfg_key == "models_dir":
                self._render_key_fields()

    def _open_dir(self, path: str):
        try:
            os.makedirs(path, exist_ok=True)
            os.startfile(path)
        except Exception as e:
            self.status_label.configure(text=f"{self.t('err_log')}: {e}")

    def _reset_defaults(self):
        if messagebox.askyesno(APP_NAME, self.t("reset_confirm")):
            with self.cfg_lock:
                self.cfg = get_default_config()
                save_config(self.cfg)
            self.overlay.apply_settings(self.cfg)
            self._build_ui(active_page="settings")
            self._refresh_devices()

    def _on_hotkey_change(self, _value=None):
        self._save_ui()
        self.toggle_btn.configure(text=self._toggle_btn_label())
        if not self.is_running:
            self.status_label.configure(text=self._ready_status_text())

    def _on_ui_lang_change(self, new_lang):
        self._save_ui()
        with self.cfg_lock:
            self.cfg["ui_lang"] = new_lang
            save_config(self.cfg)
        self._build_ui(active_page="settings")
        self._refresh_devices()

    def _on_provider_change(self, provider_name):
        models = PROVIDERS.get(provider_name, [])
        self.model_combo.configure(values=models)
        if models:
            self.model_var.set(models[0])
        self._update_model_desc()
        self._render_key_fields()
        self._save_ui()

    def _on_model_change(self, _model_name=None):
        self._save_ui()
        self._update_model_desc()
        if self.provider_var.get() == "Offline (Lokalny Whisper)":
            self._render_key_fields()

    def _save_ui(self):
        p_val = self.pos_var.get()
        pos_code = "top" if p_val == self.t("pos_top") else ("bottom" if p_val == self.t("pos_bottom") else "custom")
        with self.cfg_lock:
            self.cfg.update({
                "ui_lang": self.ui_lang_var.get(),
                "provider": self.provider_var.get(),
                "model": self.model_var.get().strip(),
                "source_lang": self.source_lang_var.get(),
                "cpu_threads": int(round(float(self.cpu_threads_var.get()))),
                "use_gpu": bool(self.use_gpu_var.get()),
                "custom_prompt": self.custom_prompt_var.get().strip(),
                "gemini_key": self.gemini_key_var.get().strip(),
                "groq_key": self.groq_key_var.get().strip(),
                "openai_key": self.openai_key_var.get().strip(),
                "deepl_key": self.deepl_key_var.get().strip(),
                "use_deepl": bool(self.use_deepl_var.get()),
                "use_context": bool(self.use_context_var.get()),
                "device_name": self.device_var.get(),
                "language": self.lang_var.get().strip() or "polski",
                "normalize_audio": bool(self.norm_var.get()),
                "mic_enabled": bool(self.mic_enabled_var.get()),
                "mic_name": self.mic_var.get(),
                "mic_language": self.mic_lang_var.get().strip() or "angielski",
                "ptt_enabled": bool(self.ptt_enabled_var.get()),
                "ptt_key": self.ptt_key_var.get(),
                "threshold": int(self.threshold_var.get()),
                "vad_silence": round(float(self.vad_var.get()), 1),
                "font_size": int(self.font_size_var.get()),
                "overlay_alpha": round(float(self.alpha_var.get()), 2),
                "overlay_pos": pos_code,
                "history_lines": int(round(float(self.history_var.get()))),
                "hide_after": int(self.hide_after_var.get()),
                "sub_border": bool(self.border_var.get()),
                "bilingual": bool(self.bilingual_var.get()),
                "click_through": bool(self.click_through_var.get()),
                "hotkey_toggle": self.hk_toggle_var.get(),
                "hotkey_hide": self.hk_hide_var.get(),
                "close_to_tray": bool(self.close_to_tray_var.get()),
                "save_logs": bool(self.save_logs_var.get()),
                "log_dir": self.log_dir_var.get(),
                "crash_dir": self.crash_dir_var.get(),
                "models_dir": self.models_dir_var.get(),
                "autostart": bool(self.autostart_var.get()),
            })
            save_config(self.cfg)

    def _write_log(self, text: str):
        with self.cfg_lock:
            enabled = bool(self.cfg.get("save_logs"))
            log_dir = (self.cfg.get("log_dir") or "").strip() or DEFAULT_LOG_DIR
        if not enabled:
            return
        try:
            os.makedirs(log_dir, exist_ok=True)
            now = datetime.now()
            path = os.path.join(log_dir, f"{APP_NAME}_{now.strftime('%Y-%m-%d')}.txt")
            with open(path, "a", encoding="utf-8") as f:
                f.write(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] {text}\n")
                f.flush()
        except Exception as e:
            self.ui_queue.put(("status", f"{self.t('err_log')}: {e}"))

    def _setup_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem(self.t("tray_show"), lambda _i, _m: self.root.after(0, self._restore_from_tray), default=True),
            pystray.MenuItem(self.t("tray_toggle"), lambda _i, _m: self.root.after(0, self._toggle)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self.t("tray_quit"), lambda _i, _m: self.root.after(0, self._quit_app)),
        )
        self.tray_icon = pystray.Icon(APP_NAME, load_or_create_logo((64, 64), "idle"), f"{APP_NAME} {APP_VERSION}", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _update_tray_icon(self, state: str):
        if self.tray_icon:
            try:
                self.tray_icon.icon = load_or_create_logo((64, 64), state)
            except Exception:
                pass

    def _start_hotkey_listener(self):
        def loop():
            prev_t, prev_h = False, False
            while self.app_alive:
                with self.cfg_lock:
                    vk_t = HOTKEY_MAP.get(self.cfg.get("hotkey_toggle", "F8"), 0x77)
                    vk_h = HOTKEY_MAP.get(self.cfg.get("hotkey_hide", "F9"), 0x78)
                cur_t = bool(ctypes.windll.user32.GetAsyncKeyState(vk_t) & 0x8000)
                cur_h = bool(ctypes.windll.user32.GetAsyncKeyState(vk_h) & 0x8000)
                if cur_t and not prev_t:
                    self.root.after(0, self._toggle)
                if cur_h and not prev_h:
                    self.root.after(0, self.overlay.toggle_manual_hide)
                prev_t, prev_h = cur_t, cur_h
                time.sleep(0.05)
        threading.Thread(target=loop, daemon=True).start()

    def _minimize_to_tray(self):
        self._save_ui()
        self.root.withdraw()

    def _restore_from_tray(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _quit_app(self):
        self.app_alive = False
        self._save_ui()
        if self.stop_event:
            self.stop_event.set()
        for stream in self.active_streams:
            try:
                stream.stop_stream()
                stream.close()
            except Exception:
                pass
        self.active_streams = []
        if self.engine:
            self.engine.close()
            self.engine = None
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        with self.pa_lock:
            try:
                self.pa.terminate()
            except Exception:
                pass
        self.root.destroy()

    def _refresh_devices(self):
        loopbacks, mics = [], []
        with self.pa_lock:
            try:
                for dev in self.pa.get_loopback_device_info_generator():
                    loopbacks.append(dev)
                wasapi_idx = self.pa.get_host_api_info_by_type(pyaudio.paWASAPI)["index"]
                for i in range(self.pa.get_device_count()):
                    info = self.pa.get_device_info_by_index(i)
                    if info["hostApi"] == wasapi_idx and info["maxInputChannels"] > 0 and not info.get("isLoopbackDevice", False):
                        mics.append(info)
            except Exception as e:
                self.status_label.configure(text=f"{self.t('err_audio')}: {e}")
                return

        self.loopbacks, self.mics = loopbacks, mics
        lb_names = [d["name"] for d in self.loopbacks]
        mic_names = [d["name"] for d in self.mics]
        self.device_combo.configure(values=lb_names)
        self.mic_combo.configure(values=mic_names)
        if lb_names:
            self.device_var.set(self.cfg["device_name"] if self.cfg["device_name"] in lb_names else lb_names[0])
        if mic_names:
            self.mic_var.set(self.cfg["mic_name"] if self.cfg["mic_name"] in mic_names else mic_names[0])

    def _toggle(self):
        now = time.time()
        if now - self._last_toggle_ts < 0.4:
            return
        self._last_toggle_ts = now
        self._stop() if self.is_running else self._start()

    def _open_stream(self, device, incoming, buf_lock, stop_ev):
        channels = max(1, int(device.get("maxInputChannels", 2)))
        rate = int(device.get("defaultSampleRate", 48000))

        def callback(in_data, _fc, _ti, _st):
            if not stop_ev.is_set():
                with buf_lock:
                    incoming.append(in_data)
            return (None, pyaudio.paContinue)

        stream = self.pa.open(
            format=pyaudio.paInt16, channels=channels, rate=rate,
            frames_per_buffer=1024, input=True, input_device_index=device["index"],
            stream_callback=callback,
        )
        stream.start_stream()
        self.active_streams.append(stream)
        return channels, rate

    def _start(self):
        if self.is_running or self.is_starting:
            return
        self._save_ui()
        prov = self.cfg["provider"]
        if (prov == "Gemini" and not self.cfg["gemini_key"]) or \
           (prov.startswith("Groq") and not self.cfg["groq_key"]) or \
           (prov.startswith("OpenAI") and not self.cfg["openai_key"]):
            self.status_label.configure(text=self.t("err_no_key"))
            self._select_page("ai")
            return

        if prov == "Offline (Lokalny Whisper)" and not find_model_path(self.cfg["model"], self.cfg.get("models_dir", DEFAULT_MODELS_DIR)):
            self.status_label.configure(text=self.t("err_no_model"))
            self._select_page("ai")
            return

        sys_dev = next((d for d in self.loopbacks if d["name"] == self.cfg["device_name"]), None)
        if not sys_dev:
            self.status_label.configure(text=self.t("err_no_device"))
            return

        vendor = self.gpu_info.get("vendor", "CPU")
        need_auto_gpu = (
            prov == "Offline (Lokalny Whisper)"
            and bool(self.cfg.get("use_gpu", True))
            and vendor in GPU_PACK_URLS
            and not is_gpu_pack_ready(vendor)
        )

        if need_auto_gpu:
            self.is_starting = True
            self.is_downloading_gpu = True
            self.toggle_btn.configure(state="disabled")
            self.status_label.configure(text=self.t("gpu_downloading"))
            if self.gpu_dl_btn and self.gpu_dl_btn.winfo_exists():
                self.gpu_dl_btn.configure(state="disabled", text=self.t("gpu_downloading"))

            def auto_gpu_worker():
                ok, err = download_and_extract_gpu_pack(vendor, lambda: not self.app_alive)
                self.ui_queue.put(("auto_gpu_ready", (ok, err, sys_dev)))

            threading.Thread(target=auto_gpu_worker, daemon=True).start()
            return

        self._finish_start(sys_dev)

    def _finish_start(self, sys_dev):
        self.is_starting = False
        self.toggle_btn.configure(state="normal")
        try:
            self.engine = TranslationEngine(self.cfg, gpu_info=self.gpu_info)
        except Exception as e:
            self.status_label.configure(text=f"{self.t('err_ai')}: {e}")
            return

        self.stop_event = threading.Event()
        self.active_streams = []

        sys_incoming, sys_lock = [], threading.Lock()
        try:
            sys_ch, sys_rate = self._open_stream(sys_dev, sys_incoming, sys_lock, self.stop_event)
        except Exception as e:
            self.engine.close()
            self.engine = None
            self.status_label.configure(text=f"{self.t('err_audio')} (System): {str(e)[:55]}")
            return

        mic_bundle = None
        if self.cfg["mic_enabled"]:
            mic_dev = next((d for d in self.mics if d["name"] == self.cfg["mic_name"]), None)
            if mic_dev:
                mic_incoming, mic_lock = [], threading.Lock()
                try:
                    mic_ch, mic_rate = self._open_stream(mic_dev, mic_incoming, mic_lock, self.stop_event)
                    mic_bundle = (mic_incoming, mic_lock, mic_ch, mic_rate)
                except Exception as e:
                    self.status_label.configure(text=f"{self.t('err_audio')} (Mic): {str(e)[:55]}")

        self.is_running = True
        self.toggle_btn.configure(text=self._toggle_btn_label(), fg_color=DANGER, hover_color=DANGER_HOVER, text_color="#FFFFFF")
        self.live_badge.configure(text=self.t("badge_live"), text_color=ACCENT)
        self._update_tray_icon("live")
        self.overlay.show_text(self.t("overlay_listening"), replace_all=True)

        threading.Thread(
            target=self._vad_capture_loop,
            args=(sys_incoming, sys_lock, sys_ch, sys_rate, self.cfg["language"], "", self.engine, self.stop_event, True, False),
            daemon=True,
        ).start()

        if mic_bundle:
            mic_incoming, mic_lock, mic_ch, mic_rate = mic_bundle
            threading.Thread(
                target=self._vad_capture_loop,
                args=(mic_incoming, mic_lock, mic_ch, mic_rate, self.cfg["mic_language"], self.t("you_prefix"), self.engine, self.stop_event, False, True),
                daemon=True,
            ).start()

    def _stop(self):
        self.is_starting = False
        self.toggle_btn.configure(state="normal")
        if self.stop_event:
            self.stop_event.set()
        for stream in self.active_streams:
            try:
                stream.stop_stream()
                stream.close()
            except Exception:
                pass
        self.active_streams = []
        if self.engine:
            self.engine.close()
            self.engine = None
        self.is_running = False
        self.toggle_btn.configure(text=self._toggle_btn_label(), fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#062016")
        self.live_badge.configure(text=self.t("badge_idle"), text_color=TEXT_MUTED)
        self._update_tray_icon("idle")
        self.rms_bar.set(0)
        self.overlay.hide()
        self.status_label.configure(text=self.t("status_stopped"))

    def _vad_capture_loop(self, incoming, buf_lock, channels: int, rate: int, target_lang: str, prefix: str, engine: TranslationEngine, stop_ev: threading.Event, update_rms_ui: bool, is_mic: bool):
        audio_queue = queue.Queue(maxsize=3)

        def worker():
            while not stop_ev.is_set():
                try:
                    pcm = audio_queue.get(timeout=0.4)
                except queue.Empty:
                    continue
                self.ui_queue.put(("status", self.t("status_translating")))
                try:
                    with self.cfg_lock:
                        norm = bool(self.cfg.get("normalize_audio", True))
                    wav_b = pcm_to_wav_16k_mono(pcm, channels, rate, normalize=norm)
                    if not wav_b:
                        continue
                    txt, orig = engine.process_audio(wav_b, target_lang)
                    if txt and not stop_ev.is_set():
                        final_txt = f"{prefix}{txt}"
                        self._write_log(final_txt)
                        self.ui_queue.put(("text", (final_txt, orig)))
                        self.ui_queue.put(("status", self.t("status_done")))
                    else:
                        self.ui_queue.put(("status", self.t("status_listening")))
                except Exception as e:
                    self.ui_queue.put(("status", f"{self.t('err_ai')}: {str(e)[:60]}"))
                finally:
                    audio_queue.task_done()

        threading.Thread(target=worker, daemon=True).start()

        pre_roll = deque(maxlen=3)
        speech_chunks = []
        speaking = False
        speech_start = 0.0
        silence_start = None

        while not stop_ev.is_set():
            time.sleep(0.1)
            with buf_lock:
                if not incoming:
                    if update_rms_ui:
                        self.ui_queue.put(("rms", 0))
                    continue
                chunk = b"".join(incoming)
                incoming.clear()

            with self.cfg_lock:
                thresh = int(self.cfg.get("threshold", 50))
                vad_silence = float(self.cfg.get("vad_silence", 0.7))
                ptt_on = is_mic and bool(self.cfg.get("ptt_enabled", False))
                ptt_vk = HOTKEY_MAP.get(self.cfg.get("ptt_key", "V"), 0x56)

            if ptt_on:
                ptt_pressed = bool(ctypes.windll.user32.GetAsyncKeyState(ptt_vk) & 0x8000)
                if ptt_pressed:
                    if not speaking:
                        speaking = True
                        speech_start = time.time()
                        speech_chunks = []
                    speech_chunks.append(chunk)
                elif speaking:
                    if time.time() - speech_start >= 0.35 and speech_chunks:
                        audio_queue.put(b"".join(speech_chunks))
                    speaking = False
                    speech_chunks = []
                continue

            audio_np = np.frombuffer(chunk, dtype=np.int16)
            rms = int(np.sqrt(np.mean(audio_np.astype(np.float32) ** 2))) if audio_np.size > 0 else 0
            if update_rms_ui:
                self.ui_queue.put(("rms", rms))

            now = time.time()
            if rms > thresh:
                if not speaking:
                    speaking = True
                    speech_start = now
                    speech_chunks = list(pre_roll)
                speech_chunks.append(chunk)
                silence_start = None
            else:
                pre_roll.append(chunk)
                if speaking:
                    speech_chunks.append(chunk)
                    if silence_start is None:
                        silence_start = now

            if speaking and ((silence_start and now - silence_start >= vad_silence) or (now - speech_start >= 8.0)):
                if now - speech_start >= 0.45:
                    raw = b"".join(speech_chunks)
                    if audio_queue.full():
                        try:
                            audio_queue.get_nowait()
                            audio_queue.task_done()
                        except queue.Empty:
                            pass
                    audio_queue.put(raw)
                speaking = False
                speech_chunks = []
                silence_start = None

    def _poll_ui_queue(self):
        while not self.ui_queue.empty():
            kind, payload = self.ui_queue.get_nowait()
            if kind == "text":
                final_txt, orig = payload
                self.overlay.show_text(final_txt, original=orig)
                stamp = datetime.now().strftime("%H:%M:%S")
                self.session_history.append(f"[{stamp}] {final_txt}")
                self._refresh_history_box()
            elif kind == "status":
                self.status_label.configure(text=payload)
            elif kind == "rms":
                with self.cfg_lock:
                    t_val = int(self.cfg.get("threshold", 50))
                self.rms_label.configure(text=f"{self.t('level')}: {payload} • {self.t('threshold')}: {t_val}")
                self.rms_bar.set(min(1.0, payload / 600.0))
            elif kind == "dl_progress":
                pct, txt = payload
                if self.dl_bar and self.dl_bar.winfo_exists():
                    self.dl_bar.set(pct)
                if self.dl_status_lbl and self.dl_status_lbl.winfo_exists():
                    self.dl_status_lbl.configure(text=txt)
            elif kind == "dl_done":
                ok, msg = payload
                self.is_downloading = False
                self.status_label.configure(text=msg)
                self._render_key_fields()
            elif kind == "gpu_dl_done":
                ok, msg = payload
                self.is_downloading_gpu = False
                self.status_label.configure(text=msg)
                self._render_key_fields()
            elif kind == "auto_gpu_ready":
                ok, err, sys_dev = payload
                self.is_downloading_gpu = False
                if ok:
                    self.status_label.configure(text=self.t("gpu_dl_done"))
                    self._render_key_fields()
                else:
                    self.status_label.configure(text=f"{self.t('gpu_dl_err')}: {err}")
                    self._render_key_fields()
                if self.app_alive and self.is_starting:
                    self._finish_start(sys_dev)

        self.overlay.check_timeout()
        self.root.after(100, self._poll_ui_queue)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _mutex = _k32.CreateMutexW(None, False, "MoneyLiveTranslator_SingleInstance_Mutex")
    if ctypes.get_last_error() == 183:
        sys.exit(0)

    app = MoneyLiveTranslatorApp()
    app.run()

# MoneyLiveTranslator

**Wydawca:** MoneyMitchStudios  
**Wersja:** 2.8.1

Lekka aplikacja desktopowa dla systemu Windows do tłumaczenia dźwięku systemowego (gry, Discord, YouTube, filmy) oraz mikrofonu na żywo w formie przezroczystej nakładki z napisami.

## Główne funkcje

- **Nowoczesny, minimalistyczny interfejs (v2.8+):** przejrzysty układ z bocznym menu, zero scrollowania i pełne skalowanie okna.
- **Darmowe tłumaczenie bez kluczy API:** lokalne rozpoznawanie mowy (`whisper.cpp`) połączone z darmowym tłumaczeniem tekstu — bez obciążania karty graficznej w grach.
- **Obsługa wielu silników AI:** Offline (Lokalny Whisper), Google Gemini, Groq (Whisper + Llama 3.3), OpenAI (Whisper + GPT-4o-mini) oraz opcjonalnie DeepL.
- **9 modeli Whisper (CPU / AMD / NVIDIA RTX):** pobieranie, usuwanie i opisy modeli prosto z aplikacji (od ultralekkiego `ggml-tiny.bin` po `ggml-large-v3-q5_0.bin`).
- **Nakładka idealna do gier:** tryb *click-through* (klikanie przez napisy), własne kolory, przezroczystość, zapamiętywanie przeciągniętej pozycji oraz tryb dwujęzyczny (oryginał + tłumaczenie).
- **Tłumaczenie dwustronne i Push-to-Talk:** jednoczesne tłumaczenie dźwięku z komputera i Twojego mikrofonu (z opcją PTT).
- **Bezpieczeństwo i diagnostyka:** szyfrowanie kluczy API przez Windows DPAPI, blokada wielu instancji, historia sesji z kopiowaniem oraz automatyczne logi awarii (`crash_YYYY-MM-DD.log`).

## Instalacja (dla użytkowników)

1. Przejdź do zakładki **Releases** po prawej stronie repozytorium.
2. Pobierz najnowszy instalator `MoneyLiveTranslator_Setup_2.8.1.exe`.
3. Zainstaluj i uruchom aplikację. W zakładce **Silnik AI** kliknij **Pobierz**, aby ściągnąć wybrany model Whispera (na CPU zalecany `ggml-base.bin` lub `ggml-small-q5_1.bin`).

## Uruchomienie ze źródeł (dla developerów)

```bash
git clone https://github.com/TWOJ-NICK/MoneyLiveTranslator.git
cd MoneyLiveTranslator
pip install -r requirements.txt
python MoneyLiveTranslator.pyw
```

> **Uwaga dla trybu Offline ze źródeł:** utwórz folder `whisper_vulkan` i wrzuć do niego pliki binarne `whisper-server.exe` oraz biblioteki `.dll` z paczki `whisper-blas-bin-x64.zip` (CPU) lub `whisper-bin-win-cuda-12.4.0-x64.zip` (NVIDIA RTX) projektu [whisper.cpp](https://github.com/ggerganov/whisper.cpp/releases).

## Domyślne skróty klawiszowe

- **`F8`** — Start / Stop tłumaczenia (konfigurowalne w Ustawieniach)
- **`F9`** — Ukryj / Pokaż napisy (konfigurowalne w Ustawieniach)

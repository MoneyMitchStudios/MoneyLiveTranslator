# MoneyLiveTranslator

**Wydawca:** MoneyMitchStudios  
**Wersja:** 2.8.3

Lekka aplikacja desktopowa dla systemu Windows do tłumaczenia dźwięku systemowego (gry, Discord, YouTube, filmy) oraz mikrofonu na żywo w formie przezroczystej nakładki z napisami.

## Główne funkcje

- **Nowoczesny, minimalistyczny interfejs (v2.8+):** przejrzysty układ z bocznym menu, zero scrollowania i pełne skalowanie okna.
- **Automatyczne wykrywanie GPU i pobieranie paczek (`tag/mf`):** aplikacja wykrywa kartę **NVIDIA** lub **AMD** i automatycznie pobiera oraz wypakowuje odpowiednią paczkę (`whisper-nvidia-cuda.zip` lub `whisper-amd-vulkan.zip`) z wydania `mf` na GitHubie przy pierwszym uruchomieniu trybu Offline z GPU.
- **Bazowy runtime `cpu_blas`:** lekki start na CPU/BLAS bez konieczności trzymania ciężkich plików GPU w podstawowym instalatorze.
- **Obsługa wielu silników AI:** Offline (Lokalny Whisper), Google Gemini, Groq (Whisper + Llama 3.3), OpenAI (Whisper + GPT-4o-mini) oraz opcjonalnie DeepL.
- **9 modeli Whisper:** pobieranie, usuwanie i opisy modeli prosto z aplikacji (od `ggml-tiny.bin` po `ggml-large-v3-q5_0.bin`).
- **Nakładka idealna do gier:** tryb *click-through* (klikanie przez napisy), własne kolory, przezroczystość, zapamiętywanie przeciągniętej pozycji oraz tryb dwujęzyczny (oryginał + tłumaczenie).
- **Bezpieczeństwo i diagnostyka:** szyfrowanie kluczy API przez Windows DPAPI, blokada wielu instancji, historia sesji z kopiowaniem oraz logi awarii (`crash_YYYY-MM-DD.log`).

## Instalacja (dla użytkowników)

1. Przejdź do zakładki **Releases** (`https://github.com/MoneyMitchStudios/MoneyLiveTranslator/releases/tag/mf` lub nowszego wydania).
2. Pobierz i zainstaluj `MoneyLiveTranslator_Setup_2.8.3.exe`.
3. Uruchom aplikację, wybierz model w zakładce **Silnik AI** i kliknij **Start** — model oraz (w razie potrzeby) paczka GPU dla NVIDIA/AMD pobiorą się automatycznie.

## Uruchomienie ze źródeł (dla developerów)

```bash
git clone https://github.com/MoneyMitchStudios/MoneyLiveTranslator.git
cd MoneyLiveTranslator
pip install -r requirements.txt
python MoneyLiveTranslator.pyw
```

> **Uwaga dla trybu Offline ze źródeł:** utwórz folder `cpu_blas` obok `MoneyLiveTranslator.pyw` i wrzuć do niego pliki bazowe CPU/BLAS (`whisper-server.exe`, `whisper.dll`, `ggml.dll`, `ggml-base.dll`, `ggml-blas.dll`, `libopenblas.dll` oraz `ggml-cpu-*.dll`). Paczki GPU pobierają się automatycznie do `%APPDATA%\MoneyLiveTranslator\gpu_runtime` z wydania `mf`.

## Domyślne skróty klawiszowe

- **`F8`** — Start / Stop tłumaczenia (konfigurowalne w Ustawieniach)
- **`F9`** — Ukryj / Pokaż napisy (konfigurowalne w Ustawieniach)

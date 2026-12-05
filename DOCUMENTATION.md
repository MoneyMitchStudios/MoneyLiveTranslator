# Dokumentacja — MoneyLiveTranslator v2.8.3

**Wydawca:** MoneyMitchStudios  
**Wersja:** 2.8.3  
**Platforma:** Windows (x64)

## 1. Przegląd działania
**MoneyLiveTranslator** przechwytuje dźwięk systemowy (WASAPI Loopback) oraz opcjonalnie sygnał z mikrofonu, wykrywa fragmenty mowy (VAD), zamienia je na tekst lub tłumaczy bezpośrednio na wybrany język i wyświetla wynik w nakładce na ekranie.

## 2. Architektura katalogów i paczek
* **Bazowy runtime `cpu_blas`:** przechowuje `whisper-server.exe` oraz biblioteki CPU/BLAS (`whisper.dll`, `ggml.dll`, `ggml-base.dll`, `ggml-blas.dll`, `libopenblas.dll`, `ggml-cpu-*.dll`). Zapewnia lekki instalator bez konieczności pakowania ciężkich plików GPU.
* **Wykrywanie GPU i paczki z wydania `tag/mf`:** aplikacja wykrywa kartę graficzną w systemie (`NVIDIA` lub `AMD`). Przy pierwszym włączeniu trybu **Offline (Lokalny Whisper)** z aktywnym **Użyj GPU** pobiera odpowiednią paczkę ZIP z wydania `https://github.com/MoneyMitchStudios/MoneyLiveTranslator/releases/tag/mf` (`whisper-nvidia-cuda.zip` lub `whisper-amd-vulkan.zip`), wypakowuje ją do `%APPDATA%\MoneyLiveTranslator\gpu_runtime` i uruchamia serwer z tego katalogu. W razie braku paczki lub błędu sieci bezpiecznie wraca do `cpu_blas`.
* **Modele Whisper (`.bin`):** pobierane na żądanie do katalogu modeli (domyślnie `%APPDATA%\MoneyLiveTranslator\models`), z obsługą usuwania, wyboru katalogu oraz limitu wątków CPU (`-t`).
* **Bezpieczeństwo i logi:** klucze API są szyfrowane przez Windows DPAPI, historia sesji jest dostępna w zakładce **Historia** (oraz opcjonalnie zapisywana do `.txt`), a błędy krytyczne zapisują się w plikach `crash_YYYY-MM-DD.log`.

## 3. Silniki tłumaczenia i klucze API
* **Offline (Lokalny Whisper):** darmowe rozpoznawanie mowy lokalnie + tłumaczenie tekstu (lub opcjonalnie DeepL).
* **Gemini / Groq / OpenAI:** silniki chmurowe. W zakładce **Silnik AI** dostępne są bezpośrednie odnośniki do paneli kluczy API oraz przycisk **Testuj połączenie**.

## 4. Nakładka napisów i skróty klawiszowe
* Nakładka obsługuje tryb *click-through* (klikanie przez napisy w grach), zmianę rozmiaru czcionki, przezroczystości, kolorów i ramki, tryb dwujęzyczny oraz przeciąganie na własną pozycję.
* Domyślne skróty: **`F8`** (Start / Stop) oraz **`F9`** (Ukryj / Pokaż napisy). W **Ustawieniach** można również wybrać, czy przycisk `X` minimalizuje okno do zasobnika systemowego (tray), czy zamyka aplikację.

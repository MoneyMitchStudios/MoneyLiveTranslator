# MoneyLiveTranslator

**Wydawca:** MoneyMitchStudios  
**Wersja:** 2.8.3  
**Licencja:** Freeware (patrz [LICENSE.txt](LICENSE.txt))

Lekka aplikacja desktopowa dla systemu Windows do tłumaczenia dźwięku systemowego (gry, Discord, YouTube, filmy) oraz mikrofonu na żywo w formie przezroczystej nakładki z napisami.

## Główne funkcje
- **Nowoczesny interfejs (v2.8+):** boczne menu, brak scrollowania, skalowalne okno oraz wybór działania przycisku `X` (tray lub zamknięcie).
- **Wykrywanie GPU i automatyczne paczki (`tag/mf`):** wykrywa karty **NVIDIA** i **AMD**, pobiera `whisper-nvidia-cuda.zip` lub `whisper-amd-vulkan.zip` z wydania `mf` na GitHubie i wypakowuje do `%APPDATA%\MoneyLiveTranslator\gpu_runtime`.
- **Bazowy runtime `cpu_blas`:** lekki start na CPU/BLAS z bezpiecznym powrotem do trybu CPU w razie potrzeby.
- **Wiele silników AI i 9 modeli Whisper:** Offline (Lokalny Whisper), Google Gemini, Groq, OpenAI oraz opcjonalnie DeepL.
- **Dokumentacja i licencja:** pełna dokumentacja znajduje się w [DOCUMENTATION.md](DOCUMENTATION.md), a warunki licencji freeware w [LICENSE.txt](LICENSE.txt).

## Instalacja i uruchomienie
1. Pobierz instalator `MoneyLiveTranslator_Setup_2.8.3.exe` z wydań na GitHubie (`https://github.com/MoneyMitchStudios/MoneyLiveTranslator/releases/tag/mf` lub nowszego wydania).
2. Zainstaluj program, wybierz model w zakładce **Silnik AI** i kliknij **Start**.

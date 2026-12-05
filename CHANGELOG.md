# Changelog

Wszystkie istotne zmiany w projekcie **MoneyLiveTranslator** (by **MoneyMitchStudios**) od wersji 1.0.

## [2.8.3] - 2026-12-05
### Dodano
- Automatyczne pobieranie i wypakowywanie paczki GPU (`whisper-nvidia-cuda.zip` lub `whisper-amd-vulkan.zip` z wydania `tag/mf`) przy pierwszym włączeniu trybu Offline z włączonym GPU — bez konieczności ręcznego klikania przycisku.
- Bezpieczny fallback do folderu `cpu_blas` w razie błędu sieci lub braku paczki GPU.
- Licencję freeware (`LICENSE.txt`) oraz dokumentację (`DOCUMENTATION.md`).

## [2.8.2] - 2026-12-05
### Zmieniono
- Zmieniono nazwę głównego folderu silnika CPU/BLAS z `whisper_vulkan` na `cpu_blas`.
### Dodano
- Automatyczne wykrywanie karty graficznej w systemie Windows (**NVIDIA / AMD / Intel**).
- Pobieranie i wypakowywanie paczek GPU z wydania GitHub Releases (`tag/mf`) do `%APPDATA%\MoneyLiveTranslator\gpu_runtime`.

## [2.8.1] - 2026-12-05
### Naprawiono
- Błąd `Read timed out` przy korzystaniu z dużych modeli Whisper (`ggml-large-v3-q5_0.bin`) — zwiększono timeout zapytania `/inference` do 90 s oraz czas oczekiwania na start serwera do 30 s.
### Zmieniono
- Zaktualizowano wydawcę aplikacji i instalatora na **MoneyMitchStudios**.

## [2.8] - 2026-12-05
### Dodano
- Całkowicie przebudowany, minimalistyczny interfejs z bocznym menu nawigacyjnym i kartami dwukolumnowymi (brak pasków przewijania).
- Możliwość swobodnej zmiany rozmiaru okna (`resizable`).
- Opcję w Ustawieniach decydującą, czy przycisk `X` minimalizuje program do traya, czy całkowicie go zamyka.

## [2.7] - 2026-12-05
### Dodano
- Czytelne opisy wszystkich modeli (chmurowych i lokalnych) w zakładce **Silnik AI** — informacja o rozmiarze, szybkości, dokładności i zalecanym sprzęcie (CPU / AMD / RTX).

## [2.6] - 2026-12-05
### Dodano
- Rozszerzoną listę 9 modeli Whisper (od `ggml-tiny.bin` po `ggml-large-v3-q5_0.bin`).
- Menedżer modeli: podgląd rozmiaru na dysku, odinstalowywanie (`🗑`) oraz wybór własnego folderu modeli.
- Kontrolę zasobów dla lokalnego Whispera: suwak limitu wątków CPU (`-t`) oraz przełącznik GPU (`--no-gpu`).
- Szyfrowanie kluczy API za pomocą Windows **DPAPI** (`CryptProtectData`).
- Klikalne linki do paneli kluczy API (Gemini, Groq, OpenAI, DeepL) oraz przycisk **Testuj połączenie**.
- Dziennik awarii `crash_YYYY-MM-DD.log` z datą i godziną oraz wyborem i otwieraniem katalogów.
- Normalizację głośności cichych głosów, pole własnego słownika (`Prompt`) oraz tryb **Push-to-Talk (PTT)**.
- Zakładkę **Historia** (ostatnie 15 zdań z kopiowaniem), zapamiętywanie własnej pozycji napisów oraz reset ustawień.
- Dynamiczny wybór wolnego portu dla `whisper-server.exe` oraz okno **O aplikacji & Changelog (`ℹ`)**.

## [2.5] - 2026-12-05
### Dodano
- Pobieranie modeli Whisper na żądanie prosto z aplikacji z paskiem postępu i bezpiecznym zapisem do `%APPDATA%`.

## [2.4] - 2026-12-05
### Dodano
- Własne skróty klawiszowe (`F1`–`F12`, `Num`, `Insert`, `Home`, `PageUp/Down`, `Pause`).
- Personalizację kolorów nakładki (tekst, tło) oraz przełącznik ramki.

## [2.3] - 2026-12-05
### Dodano
- Konwersję strumienia audio do natywnego formatu Whispera **16 kHz Mono** w `numpy`.
- Wybór języka mówiącego, filtr halucynacji, przekazywanie kontekstu (`prompt`), stałą sesję HTTP oraz Windows Mutex.
- Tryb dwujęzyczny, suwak pauzy VAD, suwak czasu znikania napisów, przycisk **Testuj napisy** oraz dynamiczną kropkę w trayu.

## [2.2] - 2026-12-04
### Dodano
- Integrację lokalnego serwera `whisper-server.exe` (`whisper.cpp`) z darmowym tłumaczeniem na język polski.
- Kompresję instalatora Inno Setup w trybie `lzma2/ultra64`.
### Naprawiono
- Błąd WASAPI `[Errno -9999] Unanticipated host error` poprzez otwieranie i zamykanie strumieni audio w głównym wątku UI.

## [2.1] - 2026-12-04
### Naprawiono
- Stabilność nakładki w trybie *click-through* oraz obsługę kontekstu rozmowy.

## [2.0] - 2026-12-03
### Dodano
- Nowy interfejs `CustomTkinter` (Dark + Emerald), obsługę wielu języków UI, Groq, OpenAI, DeepL, autostart i skróty `F8`/`F9`.

## [1.5] - 2026-12-02
### Dodano
- Tłumaczenie dwustronne (system + mikrofon), detekcję mowy (VAD), minimalizację do traya i zapisywanie historii `.txt`.

## [1.0] - 2026-12-01
### Dodano
- Pierwsze wydanie aplikacji **MoneyLiveTranslator** (WASAPI Loopback, tłumaczenie Google Gemini, nakładka napisów).

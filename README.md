# HAŁDA | SaiyanPile

Lokalna aplikacja Windows do objętości hałd na trójkątnych powierzchniach LandXML. CustomTkinter, motywy jasny i ciemny, obliczenia niezależne od GUI. Jedyne źródło wersji: `saiyanpile/_version.py`; korzystają z niego pakiet Python, okno, pomoc i metadane pliku EXE. Wersję źródeł można sprawdzić przez `python main.py --version`.

Logo i ikony znajdują się w `saiyanpile/assets`. Plik ICO zawiera rozmiary od 16 do 256 px. Po zmianie grafiki uruchom `python tools/prepare_branding.py "ścieżka/do/logo.png"`, następnie zbuduj EXE. Budowanie nie wymaga prywatnego katalogu `_INFO`.

## Uruchomienie

Python **3.11–3.13, 64-bit**, z Tcl/Tk (standardowy instalator python.org). W tym repozytorium istniejące środowisko `.venv` wskazywało niedostępnego Pythona 3.15. Do implementacji i testów utworzono osobne `.venv313`, nie zmieniając starego środowiska.

```powershell
python -m venv .venv313
.venv313/Scripts/python.exe -m pip install -r requirements.txt
.venv313/Scripts/python.exe main.py
```

Przy ponownym odtwarzaniu środowiska użyj `requirements-lock.txt` (zamrożone również zależności pośrednie). W PyCharm wskaż interpreter `.venv313/Scripts/python.exe`, plik `main.py` i katalog roboczy repozytorium. Po zainstalowaniu zależności program działa bez sieci; nie korzysta z usług zewnętrznych.

## Praca

1. Wybierz tryb A (dwa TIN), B (TIN i rzędna) lub C (odniesienie z obwiedni).
2. Otwórz plik góry, wybierz powierzchnię z listy. W A analogicznie wybierz dół. Możesz użyć dwóch powierzchni z jednego pliku.
3. Naciśnij **Analiza**. Przeczytaj liczniki elementów, informacje o jednostkach/układzie, dziurach i pokryciu.
4. Wypełnienie dziur jest opcjonalne: zaznacz odpowiedni checkbox i wykonaj analizę ponownie. Bez wypełnienia dziury zostaną pominięte.
5. Jeśli A wymaga ekstrapolacji, analiza pokaże jej pole i procent góry. Zaznacz **Akceptuję ekstrapolację dołu**, aby odblokować obliczenia. Brak pokrycia blokuje również ekstrapolację. Przejście do C odbywa się wyłącznie po kliknięciu użytkownika.
6. Naciśnij **Oblicz**. Bilans to **powyżej minus poniżej**. Wyniki częściowe oraz obszary szacunkowe są opisane w komunikatach.
7. Obróć rzut co 30°. Uzupełnij tytuł i datę raportu (RRRR-MM-DD), wybierz **Eksport PDF**. Raport zachowuje ustawiony azymut i ma jasne tło do druku.
8. **Zapisz LandXML** pozwala wybrać utworzoną lub zmodyfikowaną powierzchnię. Pełny dół z ekstrapolacją wymaga wcześniejszej zgody. Źródłowe pliki nie są automatycznie nadpisywane.

Zmiana pliku, powierzchni, trybu, rzędnej lub wypełniania dziur usuwa ważność analizy i wyników. Zmiana motywu, azymutu, tytułu czy daty raportu nie zmienia geometrii. Przy małym oknie panel Analiza/Wyniki przechodzi pod dane i podgląd; formularz oraz wyniki są przewijane. Długie zadania mają oddzielny wątek i stan/postęp. Zamknięcie podczas zadania wymaga potwierdzenia; proces kończy się po ukończeniu zadania.

## Dane demonstracyjne

- `examples/piramida.xml`: góra z czterech trójkątów, podstawa 20 × 20 m, wysokość 10 m; objętość względem drugiej powierzchni = **1333,333333… m³**, poniżej = 0.
- `examples/demo.xml`: przykładowa hałda i poziome podłoże 114 m. Sztuczne dane do prezentacji interfejsu; oznaczenie EPSG jest demonstracyjne.
- Odtworzenie przykładów: `python tools/generate_demo.py`.

## Testy i pomiary

```powershell
.venv313/Scripts/python.exe -m pytest -q
.venv313/Scripts/python.exe tools/gui_smoke.py
.venv313/Scripts/python.exe tools/benchmark.py --size 101 --output output/benchmark_20000.json
.venv313/Scripts/python.exe main.py --self-test output/selftest_python
```

`gui_smoke.py` otwiera okno i zapisuje zrzuty w `output/qa`. Testy obliczeń nie potrzebują działającego okna. Wyniki przeprowadzonej weryfikacji, pomiary oraz rozróżnienie testów od niezweryfikowanych założeń: [docs/WALIDACJA.md](docs/WALIDACJA.md).

Przyszłe dane kontrolne dodawaj do `tests/data/validation.json`; instrukcja i format znajdują się w `tests/data/README.md`. Można wskazać dwa pliki lub różne powierzchnie jednego pliku, tryb, tolerancje i oczekiwane objętości. Dużych plików nie trzeba umieszczać w repozytorium.

## Windows EXE

Gotowy pojedynczy plik po kompilacji: **`dist/SaiyanPile.exe`**. Zawiera interpreter, Tcl/Tk, CustomTkinter, biblioteki obliczeniowe, czcionki i eksport PDF. Nie wymaga instalacji Pythona ani dostępu do internetu na komputerze odbiorcy.

```powershell
# Automatycznie: wykrycie Pythona 3.11-3.13 (64-bit), osobne środowisko, testy i PyInstaller
./build.ps1
# albo ze wskazaniem interpretera
./build.ps1 -PythonPath 'C:/ścieżka/do/python.exe'
# albo w już przygotowanym środowisku
.venv313/Scripts/python.exe -m PyInstaller --noconfirm SaiyanPile.spec
# test zbudowanej aplikacji (powstaje selftest.json, XML, PNG i PDF)
Start-Process -FilePath ./dist/SaiyanPile.exe -ArgumentList '--self-test output/selftest_exe' -Wait -WindowStyle Hidden
Get-Content output/selftest_exe/selftest.json
```

Skrypt preferuje `.venv313`, następnie sprawdza dostępne interpretery, instalacje pyenv i launcher `py`. Aktywne środowisko z nieobsługiwanym Pythonem nie blokuje automatycznego wyboru. Jawny `-PythonPath` jest sprawdzany przed instalacją. Środowiska budowania są oddzielone według wersji, np. `.venv-build-3.13`; stary katalog `.venv-build` pozostaje nietknięty. Instalowane są wyłącznie gotowe koła, aby brak zgodnej paczki nie uruchamiał kompilacji NumPy ze źródeł.

Wersja katalogowa: `./build.ps1 -PythonPath '…/python.exe' -OneDir`; wynik `dist/SaiyanPile/SaiyanPile.exe`. Alternatywnie ustaw `$env:SAIYANPILE_ONEDIR='1'` przed uruchomieniem PyInstaller. Wersja katalogowa ułatwia diagnostykę i wymianę bibliotek DLL. Plik pojedynczy przy starcie rozpakowuje zależności do katalogu tymczasowego, więc pierwsze uruchomienie może trwać kilka sekund. Dystrybucja nie jest podpisana cyfrowo. Zachowaj informacje licencyjne bibliotek przy dalszym udostępnianiu. Szczegóły: [docs/ARCHITEKTURA.md](docs/ARCHITEKTURA.md).

Budowanie wymaga Windows i wcześniej pobranych pakietów. Instalacja offline: przygotuj na komputerze z internetem koła dla tej samej wersji Pythona i architektury przez `python -m pip download -r requirements-lock.txt -d wheelhouse`, a potem `python -m pip install --no-index --find-links wheelhouse -r requirements-lock.txt`.

## Metody i ograniczenia

Źródłowe TIN nie są odtwarzane z chmury punktów. Przecięcia trójkątów obu modeli dzielą obszar na części, na których różnica wysokości jest liniowa. Dodatnią i ujemną część całkujemy oddzielnie po przecięciu poziomem zerowym. Obwiednia i dziury używają triangulacji ograniczonej krawędziami, bez otoczki wypukłej. Ekstrapolacja bierze wysokości z najbliższych odcinków brzegu, a następnie tworzy liniową siatkę w brakującym obszarze; nie przedłuża nachylenia terenu. Każde uzupełnienie to oszacowanie, a nie odtworzenie pomierzonego terenu.

Wymagany jest jednoznaczny teren 2,5D (jedna wysokość dla XY), nie bryła z nawisami. Brak automatycznej transformacji układów, przeliczania jednostek, importu DXF oraz zapisu projektu. Wykrywane są zamknięte dziury w sumie trójkątów; luk połączonych z zewnętrzem nie można wiarygodnie rozpoznać jako ubytków. Małe lub bardzo wąskie trójkąty oraz niezgodność datum wysokościowego wymagają kontroli w danych źródłowych. Podgląd i PDF rysują wszystkie trójkąty źródłowego TIN, bez limitu 20 000 i bez sztucznych przerw. Dla gęstych siatek wyłączane są tylko linie krawędzi. Metodę oraz pomiary na rzeczywistych modelach opisano w [docs/PODGLAD.md](docs/PODGLAD.md). Dokładność geodezyjna i wydajność dla milionów trójkątów nie zostały potwierdzone.

W zakładce **Analiza** układ zadeklarowany, sugestie z wartości XY i ręczny wybór są pokazywane oddzielnie. Zakładka **Układy i osie** pozwala zadeklarować EPSG:2176–2180 oraz jawnie wskazać kolejność zapisu NE/EN. Zmiana wyboru wymaga ponownej analizy. Szacowanie działa offline przez pyproj/PROJ; nie potwierdza CRS i nie transformuje danych. Diagnostyka pozostaje w aplikacji, a sugestie nie są zapisywane jako pewne w eksporcie. Reguły, ograniczenia i pakowanie: [docs/CRS.md](docs/CRS.md).

Kod: `saiyanpile/model.py`, `landxml.py`, `crs.py`, `engine.py`, `workflow.py`, `gui.py`, `view.py`, `report.py`. Szczegółowe decyzje, źródła dokumentacji bibliotek i licencje: [docs/ARCHITEKTURA.md](docs/ARCHITEKTURA.md). Log błędów aplikacji: `%TEMP%/SaiyanPile/application.log`.

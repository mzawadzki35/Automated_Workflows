# Lab08 w GitHub Actions

[Otwórz Lab08 Katowice InSAR](https://github.com/mzawadzki35/Automated_Workflows/actions/workflows/lab08.yml). Wybierz **Run workflow** na gałęzi **main**. Obliczenia wykonuje zdalny Linux. Nie trzeba instalować SNAP, SNAPHU, WSL ani Dockera na laptopie.

| Tryb | Zakres |
|---|---|
| `probe` | Sprawdza narzędzia i dostęp anonimowy. Nie pobiera pełnych scen. |
| `december` | Para 8–20 grudnia 2019, obliczenia SNAP, oceny Southwest 0,05 i 0,55, raporty i eksport SQL. |
| `both` | Dodaje parę 20 grudnia 2019 – 1 stycznia 2020 w tym samym katalogu. Zapis etapów pozwala sprawdzić ponowne użycie sceny z 20 grudnia. |

## Jednorazowe przygotowanie dla december i both

1. Załóż bezpłatne [konto NASA Earthdata](https://urs.earthdata.nasa.gov/users/new) i aktywuj je. Zaloguj się do [ASF Vertex](https://search.asf.alaska.edu/) i zaakceptuj dostęp ASF, jeśli pojawi się prośba.
2. W [Earthdata Login](https://urs.earthdata.nasa.gov/) wybierz **Generate Token**. [Instrukcja NASA](https://urs.earthdata.nasa.gov/documentation/for_users/user_token).
3. Otwórz [sekrety GitHub Actions](https://github.com/mzawadzki35/Automated_Workflows/settings/secrets/actions/new). Ustaw nazwę `EARTHDATA_TOKEN` i wklej sam token jako wartość. Nie umieszczaj go w kodzie, opisie zadania ani w rozmowie. Po zakończeniu możesz usunąć sekret i unieważnić token.
4. Uruchom tryb **both**, jeśli chcesz sprawdzić ponowne wykorzystanie danych. Każde uruchomienie zaczyna od nowa na osobnym serwerze. Sekret jest przekazywany tylko do kroku pobierania danych.

## Jak odczytać wynik

Po wykonaniu obliczeń pobierz z sekcji **Artifacts** archiwum **Lab08-Katowice**. Repozytorium jest publiczne. Artefakt obejmuje wyniki ćwiczenia i metadane przetwarzania. Nie zawiera surowych archiwów SLC. Raporty wewnątrz artefaktu mogą mieć odnośniki do rastrów z tymczasowego serwera. Korzystaj z dołączonych grafik, plików CSV i bazy SQLite.

- W `evidence/qc.csv` porównaj próg, liczbę pikseli i status. Obie oceny powinny dotyczyć tego samego attempt_id.
- W `report_southwest` i `report_southwest_qc055` porównaj wykresy i transect.csv. Udział próbek profilu i pokrycie pikseli obszaru to różne miary.
- W `evidence/stages.csv` sprawdź stan split_orbit dla 20 grudnia w drugiej parze. Potwierdzeniem jest wpis reused.
- Otwórz `catalogue.sqlite` i wykonaj pierwsze dwa zapytania z [queries.sql](../lab-insar/queries.sql).

Sam sukces trybu probe nie potwierdza wykonania interferogramu. Pełny przebieg wymaga dostępu do danych, orbit i modelu terenu. W razie błędu sprawdź nazwę pierwszego nieudanego kroku. Częściowy artefakt może pochodzić z nieukończonego zadania.

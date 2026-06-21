# Laboratorium 12 — Business Intelligence (Metabase)

**Nowoczesne Technologie Przetwarzania Danych**
Politechnika Bydgoska im. Jana i Jędrzeja Śniadeckich
Wydział Telekomunikacji, Informatyki i Elektrotechniki

**Autor:** Julia Łabędzka, nr albumu: 122478

---

## Opis projektu

Projekt realizuje proces Business Intelligence: dane transakcji ładowane są do bazy
PostgreSQL, a następnie analizowane i wizualizowane w narzędziu Metabase (pytania,
wykresy, dashboard, wskaźniki KPI).

## Zawartość repozytorium

- `docker-compose.yml` — definicja kontenerów PostgreSQL + Metabase
- `make_transactions.py` — generator przykładowych danych (`data/transactions.csv`)
- `load_to_postgres.py` — skrypt ładujący dane do PostgreSQL
- `data/transactions.csv` — przykładowe dane (300 transakcji)
- `screenshots/` — zrzuty ekranu z wykonania ćwiczeń

## Sposób uruchomienia

1. Uruchom kontenery:
   ```bash
   docker compose up -d
   ```
2. Sprawdź, że działają:
   ```bash
   docker compose ps
   ```
3. Zainstaluj biblioteki i załaduj dane:
   ```bash
   pip install pandas sqlalchemy psycopg2-binary
   python make_transactions.py
   python load_to_postgres.py
   ```
4. Otwórz Metabase: <http://localhost:3000> i utwórz konto administratora.

Użyte obrazy: `postgres:16`, `metabase/metabase:latest`.

---

## Zadanie 1 — Przygotowanie środowiska

Środowisko uruchomiłam przy użyciu Dockera i Docker Compose. W pliku `docker-compose.yml`
zdefiniowałam dwa kontenery: bazę danych PostgreSQL (obraz `postgres:16`, pełniącą rolę
hurtowni danych analitycznych) oraz narzędzie BI Metabase (obraz `metabase/metabase:latest`).
Dla PostgreSQL ustawiłam użytkownika `bi`, hasło `bi` oraz bazę `ntpd`, a dane bazy zapisałam
w wolumenie `pgdata`, aby były trwałe między restartami. Oba kontenery uruchomiłam poleceniem
`docker compose up -d`, a ich działanie sprawdziłam poleceniem `docker compose ps` — oba miały
status `Up` (PostgreSQL na porcie 5432, Metabase na 3000). Następnie otworzyłam interfejs
Metabase pod adresem `http://localhost:3000` i utworzyłam konto administratora.

Sposób uruchomienia: `docker compose up -d`. Użyte obrazy: `postgres:16`, `metabase/metabase:latest`.

![Zadanie 1 — docker compose ps](screenshots/zad1a.png)
![Zadanie 1 — Metabase](screenshots/zad1b.png)

---

## Zadanie 2 — Załadowanie danych do bazy analitycznej

Jako dane wejściowe przygotowałam zbiór transakcji (`transactions.csv`) o polach:
`event_time`, `user_id`, `category`, `amount`, `status` — łącznie 300 rekordów rozłożonych
w czasie. Dane załadowałam do bazy PostgreSQL skryptem w Pythonie wykorzystującym biblioteki
`pandas` i `SQLAlchemy`: plik CSV wczytałam do DataFrame, a następnie zapisałam do tabeli
`transactions` metodą `df.to_sql(...)` z opcją `if_exists="replace"`. Skrypt potwierdził
załadowanie 300 wierszy. W Metabase dodałam połączenie do bazy (typ PostgreSQL, baza `ntpd`,
użytkownik `bi`). W polu *Host* użyłam `host.docker.internal`, ponieważ w środowisku Docker
Desktop na Windows komunikacja między kontenerami po nazwie usługi nie działała. Po zapisaniu
połączenia sprawdziłam, że tabela `transactions` jest widoczna w sekcji *Browse data*.

```python
engine = create_engine("postgresql+psycopg2://bi:bi@localhost:5432/ntpd")
df = pd.read_csv("data/transactions.csv")
df.to_sql("transactions", engine, if_exists="replace", index=False)
```

![Zadanie 2 — załadowanie danych](screenshots/zad2a.png)
![Zadanie 2 — połączenie z bazą](screenshots/zad2b.png)
![Zadanie 2 — podgląd tabeli](screenshots/zad2c.png)

---

## Zadanie 3 — Pytania (questions) i wykresy

Utworzyłam trzy pytania (questions). Pierwsze zbudowałam wizualnym kreatorem (bez SQL) i
przedstawiłam jako KPI/tabelę. Drugie to agregacja według kategorii (liczba zdarzeń i suma
wartości) w formie wykresu słupkowego. Trzecie zapisałam jako zapytanie SQL i również
zwizualizowałam wykresem słupkowym.

Zapytanie SQL:

```sql
SELECT category,
       COUNT(*)    AS events,
       SUM(amount) AS revenue
FROM transactions
WHERE status = 'paid'
GROUP BY category
ORDER BY revenue DESC;
```

**Dobór wykresów:** dane szczegółowe (pojedyncze rekordy, wiele kolumn) przedstawiłam w formie
tabeli, bo najlepiej nadaje się do przeglądania wartości. Agregacje po kategorii zwizualizowałam
wykresem słupkowym, ponieważ służy on do porównywania wartości między kategoriami — długość
słupka od razu pokazuje, która kategoria jest największa. Wykres kołowy odrzuciłam (gorzej
porównuje zbliżone wartości), a liniowy zarezerwowałam dla danych w czasie.

![Zadanie 3 — pytania i wykresy](screenshots/zad3.png)

---

## Zadanie 4 — Budowa dashboardu

Utworzyłam pulpit (dashboard) o nazwie `sprzedaz` i umieściłam na nim cztery karty: KPI
łącznego przychodu (44 196,6), tabelę przychodu według kategorii, wykres słupkowy liczby i sumy
transakcji według kategorii oraz wykres liniowy trendu sprzedaży w czasie. Karty rozmieściłam
tak, aby najważniejszy wskaźnik i zestawienia były u góry, a wykres szczegółowy niżej. Dodałam
filtr pulpitu typu *Kategoria* i połączyłam go z kartami zawierającymi kolumnę `category`.
Sprawdziłam interaktywność — po wybraniu kategorii (np. `games`) powiązane karty automatycznie
się aktualizują, pokazując dane tylko dla wybranej kategorii. Dodatkowo przygotowałam analizę
trendu sprzedaży w czasie (wykres liniowy z grupowaniem po dniu), co realizuje wymaganie na
ocenę najwyższą.

Zapytanie trendu (rzutowanie tekstu na timestamp):

```sql
SELECT DATE_TRUNC('day', event_time::timestamp) AS dzien,
       SUM(amount) AS revenue
FROM transactions
WHERE status = 'paid'
GROUP BY dzien
ORDER BY dzien;
```

![Zadanie 4 — dashboard](screenshots/zad4b.png)
![Zadanie 4 — dashboard z filtrem](screenshots/zad4d.png)

---

## Zadanie 5 — Wskaźniki, analiza i udostępnianie wyników

Zdefiniowałam dwa wskaźniki biznesowe (KPI): **łączny przychód** (suma wartości transakcji
opłaconych — 44 196,6) oraz **średnią wartość transakcji** (245,54). Przygotowałam analizę
odpowiadającą na pytanie *„które kategorie generują największy przychód?"* — najwyższy przychód
generuje kategoria `books`, a w dalszej kolejności `music` i `games`. Wyniki udostępniłam,
eksportując dane pytania do pliku CSV; pytania zapisałam też w kolekcji *Nasza analityka*, a
pulpit można udostępnić linkiem publicznym.

**Różnice:**

- **Przetwarzanie danych a warstwa BI:** przetwarzanie danych (np. w Apache Spark) to etap
  przygotowania — czyszczenie, transformacje, agregacje, ładowanie do bazy. Warstwa BI
  (Metabase) działa na już przygotowanych danych i służy do ich prezentacji oraz interpretacji
  dla odbiorcy biznesowego.
- **Dashboard a raport statyczny:** dashboard jest interaktywny — użytkownik zmienia filtry, a
  karty aktualizują się i pokazują aktualne dane z bazy. Raport statyczny to „zamrożony" obraz
  danych w jednym momencie (np. PDF), którego nie da się przefiltrować ani odświeżyć.
- **Zapytanie ad-hoc a zdefiniowany wskaźnik:** zapytanie ad-hoc to jednorazowe pytanie zadane
  doraźnie. Zdefiniowany wskaźnik (KPI) to trwała, nazwana metryka liczona zawsze w ten sam
  sposób — spójna, powtarzalna i porównywalna w czasie.

**Porównanie Metabase z innym narzędziem BI (Apache Superset):** Metabase jest prostszy i
szybszy we wdrożeniu, ma przyjazny wizualny kreator pytań i sprawdza się tam, gdzie z danych
korzystają osoby nietechniczne. Apache Superset oferuje bogatsze, bardziej zaawansowane
wizualizacje i większą kontrolę, ale jest trudniejszy w konfiguracji. Metabase jest więc
wygodniejszy do szybkiej, prostej analizy, a Superset — gdy potrzebne są zaawansowane
wizualizacje i elastyczność.

![Zadanie 5 — KPI średnia wartość transakcji](screenshots/zad5a.png)
![Zadanie 5 — eksport / analiza](screenshots/zad5c.png)

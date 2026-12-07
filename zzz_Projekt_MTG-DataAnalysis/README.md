# Was macht eine Magic-Karte wertvoll? – Preisfaktoren im Scryfall-Datensatz

Semesterprojekt im Kurs **Data Science Programmierung mit Python (DataPy)**, BHT Berlin, WiSe 26/27
Benjamin Friedman

## Fragestellung

- **Hauptfrage:** Welche Eigenschaften einer *Magic: The Gathering*-Karte hängen mit ihrem Marktpreis zusammen (z. B. Seltenheit, Alter, Reserved List, Anzahl der Nachdrucke, Format-Legalität, Beliebtheit im Commander-Format)?
- **Teilfrage:** Gibt es „Power Creep“, d. h. werden Kreaturen im Verhältnis zu ihren Manakosten über die Jahre stärker?

## Projektstruktur

```
zzz_Projekt_MTG-DataAnalysis/
├── data/
│   ├── raw/                  ← Rohdaten von Scryfall (nicht im Repository, siehe unten)
│   └── processed/            ← bereinigte Daten, erzeugt von 01_data-cleaning.ipynb
├── docs/                     ← Anforderungen an Dokumentation und Präsentation
├── figures/                  ← exportierte Grafiken
├── 01_data-cleaning.ipynb    ← Datenbereinigung
├── 02_visualisation.ipynb    ← Visualisierungen
└── README.md
```

## Setup

Voraussetzung: Python 3.14. Im Wurzelordner des Repositorys:

```bash
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```

In VS Code anschließend im Notebook über „Select Kernel“ die `.venv` auswählen.

## Daten beschaffen

Die Rohdaten sind wegen ihrer Größe **nicht im Repository** enthalten (`data/` steht in `.gitignore`). Sie müssen einmalig von Scryfall heruntergeladen werden.

### Benötigte Dateien

| Datei | Inhalt | Größe (komprimiert) |
|---|---|---|
| **Oracle Cards** | eine Zeile pro Karte – Hauptdatensatz | ca. 25 MB |
| **Default Cards** | eine Zeile pro Druckversion – für Nachdrucke, Erstdruck und günstigsten Preis | ca. 80 MB |

Beide Dateien im Format **JSON Lines, gzip-komprimiert** (`.jsonl.gz`).

### Variante A: Download per Skript (empfohlen)

Im Projektordner (`zzz_Projekt_MTG-DataAnalysis/`) mit der aktivierten `.venv` ausführen:

```python
from datetime import date
from pathlib import Path
import requests

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "DataPyProject/1.0", "Accept": "application/json"}

bulk = requests.get("https://api.scryfall.com/bulk-data", headers=HEADERS).json()
heute = date.today().strftime("%Y%m%d")

for typ, name in [("oracle_cards", "oracle-cards"), ("default_cards", "default-cards")]:
    url = next(b["jsonl_download_uri"] for b in bulk["data"] if b["type"] == typ)
    ziel = RAW_DIR / f"{name}-{heute}.jsonl.gz"
    with requests.get(url, headers=HEADERS, stream=True) as r:
        r.raise_for_status()
        with open(ziel, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    print("gespeichert:", ziel)
```

### Variante B: Manueller Download

1. https://scryfall.com/docs/api/bulk-data öffnen.
2. Bei **Oracle Cards** und **Default Cards** jeweils die Datei im Format *JSON Lines* herunterladen.
3. Beide Dateien nach `data/raw/` verschieben und nach dem Schema `oracle-cards-JJJJMMTT.jsonl.gz` bzw. `default-cards-JJJJMMTT.jsonl.gz` benennen (Datum des Downloads).

### Dateinamen und Stichtag anpassen

Die Notebooks sind auf den Datenstand **24.11.2026** eingestellt:

```
data/raw/oracle-cards-20261124.jsonl.gz
data/raw/default-cards-20261124.jsonl.gz
```

Scryfall stellt immer nur den **aktuellen** Datenstand bereit; ältere Dateien können nicht heruntergeladen werden. Bei einem neuen Download daher in `01_data-cleaning.ipynb` (Abschnitt 1 und 6) die Dateinamen und `STICHTAG` auf das neue Datum ändern.

**Hinweis:** Preise ändern sich täglich. Mit einem neueren Datenstand weichen einzelne Zahlen und Ergebnisse leicht von der Dokumentation ab; die grundsätzlichen Zusammenhänge sollten erhalten bleiben.

## Ausführungsreihenfolge

1. `01_data-cleaning.ipynb` – liest die Rohdaten, bereinigt sie und speichert `data/processed/cards_clean.parquet` (und `.csv`).
2. `02_visualisation.ipynb` – liest `cards_clean.parquet`.

## Datenquelle und Lizenz

- Kartendaten: [Scryfall](https://scryfall.com), Nutzung gemäß den [Scryfall-API-Bedingungen](https://scryfall.com/docs/api) mit Quellenangabe.
- *Magic: The Gathering*, Kartennamen und -texte © Wizards of the Coast LLC. Dieses Projekt ist nicht mit Wizards of the Coast oder Scryfall verbunden.
- Preise: Cardmarket (EUR) bzw. TCGplayer (USD), bereitgestellt über Scryfall.

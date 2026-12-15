# Vaigai Parcel Service (VPS) — CLI & Billing Tool

A Python standard-library toolkit for Vaigai Parcel Service (VPS) to validate daily booking CSV exports, compute parcel charges across service tiers, find shortest van routes between central Tamil Nadu towns, and generate monthly business customer bills.

## Setup & How to Run

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Mac/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python -m pytest -v
python bench.py
```

## CLI Commands (`vps.py`)

| Command | What it does | Exit codes |
| :--- | :--- | :--- |
| `python vps.py summary <bookings.csv>` | Validates bookings and prints valid count, rejected count, total charge, and per-service counts. | `0` on success; `1` if the file is missing |
| `python vps.py export <bookings.csv> <output.json>` | Exports valid parcel details, total charge, and rejected rows to a JSON file, creating parent directories if needed. | `0` on success; `1` if the input file is missing |
| `python vps.py route <from> <to> [--roads <file>]` | Computes the shortest road route and distance in km using Dijkstra's algorithm (defaults to `data/roads.csv`). | `0` on route found or no route; `1` if a town is unknown or the roads file is missing |

#!/usr/bin/env python3
"""
Erzeugt eine kompakte catalog.json aus den öffentlichen Rebrickable-CSV-Dateien.
Kein API-Key und keine externen Pakete erforderlich.
Aufruf: python build_catalog.py
"""
import csv
import gzip
import io
import json
import urllib.request

THEMES_URL = "https://cdn.rebrickable.com/media/downloads/themes.csv.gz"
SETS_URL = "https://cdn.rebrickable.com/media/downloads/sets.csv.gz"
MIN_YEAR = 2005
MIN_PARTS = 15

def fetch_csv(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "BrickSchatz-CatalogBuilder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        with gzip.GzipFile(fileobj=io.BytesIO(resp.read())) as gz:
            text = io.TextIOWrapper(gz, encoding="utf-8")
            return list(csv.DictReader(text))

def main():
    print("Lade Themenwelten...")
    themes_rows = fetch_csv(THEMES_URL)
    themes = {r["id"]: (r["name"], r["parent_id"]) for r in themes_rows}

    def get_root_theme(tid: str) -> str:
        seen = set()
        curr = tid
        while curr in themes and curr not in seen:
            seen.add(curr)
            name, parent = themes[curr]
            if not parent:
                return name
            curr = parent
        return themes.get(tid, ("Sonstige", ""))[0]

    print("Lade LEGO-Sets...")
    sets_rows = fetch_csv(SETS_URL)
    catalog = {}

    for row in sets_rows:
        try:
            year = int(row["year"])
            parts = int(row["num_parts"])
        except ValueError:
            continue
        if year < MIN_YEAR or parts < MIN_PARTS:
            continue

        raw_num = row["set_num"].strip()
        # Standard-Suffix "-1" entfernen (z. B. "70749-1" -> "70749")
        set_num = raw_num[:-2] if raw_num.endswith("-1") else raw_num
        theme = get_root_theme(row["theme_id"])
        catalog[set_num] = [row["name"].strip(), theme, year, parts]

    with open("catalog.json", "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, separators=(",", ":"))

    print(f"Fertig! {len(catalog)} Sets in catalog.json gespeichert.")

if __name__ == "__main__":
    main()
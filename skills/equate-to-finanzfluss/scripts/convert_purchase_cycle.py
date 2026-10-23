#!/usr/bin/env python3
"""Convert an Equate 'Purchase cycle summary' CSV to Finanzfluss Copilot CSV format.

Input:  Semicolon-delimited CSV exported from Equate with columns:
        Contribution date; Contribution type; Status; Amount; Currency; Purchase date; Shares

Output: Finanzfluss-compatible CSV written to stdout (or --output path) with columns:
        Datum;ISIN;Name;Typ;Transaktion;Preis;Anzahl;Gebühren;Steuern;Währung;Wechselkurs
"""

import argparse
import csv
import sys

MONTHS = {
    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
    "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
    "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
}

HEADER = [
    "Datum", "ISIN", "Name", "Typ", "Transaktion",
    "Preis", "Anzahl", "Gebühren", "Steuern", "Währung", "Wechselkurs",
]


def convert_date(date_str):
    """'30 Sep 2026' -> '30.09.2026'"""
    parts = date_str.strip().split()
    return f"{parts[0].zfill(2)}.{MONTHS[parts[1]]}.{parts[2]}"


def fmt_decimal(value, places=2):
    return f"{value:.{places}f}".replace(".", ",")


def convert(input_path, isin, name, typ, output_path=None):
    rows = []
    with open(input_path, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=";", quotechar='"')
        next(reader)  # skip header
        for row in reader:
            if len(row) < 7:
                continue
            amount_str = row[3].strip()
            shares_str = row[6].strip()
            amount = float(amount_str.replace(",", "."))
            shares = float(shares_str.replace(",", "."))
            if shares == 0:
                continue
            price_per_share = amount / shares
            rows.append([
                convert_date(row[5].strip()),  # purchase date
                isin,
                name,
                typ,
                "Kauf",
                fmt_decimal(price_per_share),
                shares_str,
                "0,00",
                "0,00",
                "EUR",
                "",
            ])

    dest = open(output_path, "w", encoding="utf-8", newline="") if output_path else sys.stdout
    writer = csv.writer(dest, delimiter=";", quotechar='"', quoting=csv.QUOTE_NONE)
    writer.writerow(HEADER)
    for r in rows:
        writer.writerow(r)
    if output_path:
        dest.close()
        print(f"Wrote {len(rows)} rows to {output_path}", file=sys.stderr)
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to Equate purchase cycle summary CSV")
    parser.add_argument("--isin", required=True, help="ISIN of the stock (e.g. DE0007164600)")
    parser.add_argument("--name", required=True, help="Stock name (e.g. 'SAP SE')")
    parser.add_argument("--typ", default="Aktie", help="Asset type for Finanzfluss (default: Aktie)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    args = parser.parse_args()
    convert(args.input, args.isin, args.name, args.typ, args.output)

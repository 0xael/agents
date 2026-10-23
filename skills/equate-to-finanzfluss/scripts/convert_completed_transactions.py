#!/usr/bin/env python3
"""Convert an Equate 'Completed Transactions' XLSX to Finanzfluss Copilot CSV format.

Input:  XLSX exported from Equate with columns:
        Order reference | Date | Order type | Quantity | Status | Execution price |
        Instrument | Product type | Strike price / cost basis | Taxes withheld |
        Fees | Net proceeds | ...

Output: Finanzfluss-compatible CSV written to stdout (or --output path) with columns:
        Datum;ISIN;Name;Typ;Transaktion;Preis;Anzahl;Gebühren;Steuern;Währung;Wechselkurs
"""

import argparse
import csv
import sys
from datetime import datetime

try:
    import openpyxl
except ImportError:
    print("Error: openpyxl is required. Install with: pip3 install openpyxl", file=sys.stderr)
    sys.exit(1)

HEADER = [
    "Datum", "ISIN", "Name", "Typ", "Transaktion",
    "Preis", "Anzahl", "Gebühren", "Steuern", "Währung", "Wechselkurs",
]

ORDER_TYPE_MAP = {
    "Sell at market price": "Verkauf",
    "Buy at market price": "Kauf",
    "Dividend": "Dividende",
}


def fmt(val, decimals=2):
    if val is None or val == "-":
        return "0,00"
    return f"{float(val):.{decimals}f}".replace(".", ",")


def convert(input_path, isin, name, typ, output_path=None):
    wb = openpyxl.load_workbook(input_path, read_only=True)
    ws = wb.active

    rows_out = []
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i < 4:
            continue  # skip metadata rows
        if i == 4:
            continue  # skip header row

        order_ref, date, order_type, quantity, status = row[0:5]
        exec_price = row[5]
        taxes = row[9]
        fees = row[10]

        if status != "Executed":
            continue

        transaktion = ORDER_TYPE_MAP.get(str(order_type), str(order_type))

        if isinstance(date, datetime):
            datum = date.strftime("%d.%m.%Y")
        else:
            datum = str(date)

        rows_out.append([
            datum,
            isin,
            name,
            typ,
            transaktion,
            fmt(exec_price),
            fmt(quantity, 6),
            fmt(fees),
            fmt(taxes),
            "EUR",
            "",
        ])

    dest = open(output_path, "w", encoding="utf-8", newline="") if output_path else sys.stdout
    writer = csv.writer(dest, delimiter=";", quotechar='"', quoting=csv.QUOTE_NONE)
    writer.writerow(HEADER)
    for r in rows_out:
        writer.writerow(r)
    if output_path:
        dest.close()
        print(f"Wrote {len(rows_out)} rows to {output_path}", file=sys.stderr)
    return len(rows_out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to Equate completed transactions XLSX")
    parser.add_argument("--isin", required=True, help="ISIN of the stock (e.g. DE0007164600)")
    parser.add_argument("--name", required=True, help="Stock name (e.g. 'SAP SE')")
    parser.add_argument("--typ", default="Aktie", help="Asset type for Finanzfluss (default: Aktie)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    args = parser.parse_args()
    convert(args.input, args.isin, args.name, args.typ, args.output)

---
name: equate-to-finanzfluss
description: Convert Equate (employee stock purchase plan) CSV/XLSX exports to Finanzfluss Copilot CSV format. Use when the user wants to convert Equate purchase cycle summaries or completed transactions into a format uploadable to finanzfluss.de. Triggers on mentions of Equate, Finanzfluss, stock purchase plan CSV conversion, ESPP export, or "convert to Finanzfluss".
---

# Equate to Finanzfluss CSV Converter

Convert exports from Equate (employee stock purchase plan platform) into the CSV format expected by [Finanzfluss Copilot](https://www.finanzfluss.de/copilot/).

## Supported Equate exports

1. **Purchase cycle summary** (`.csv`) — periodic buy transactions from payroll contributions and employer matching
2. **Completed transactions** (`.xlsx`) — sells, dividends, and other executed orders

## Finanzfluss CSV format

Finanzfluss Copilot expects:
- **Delimiter**: semicolon (`;`)
- **Decimal separator**: comma (German locale, e.g. `188,79`)
- **Date format**: `DD.MM.YYYY`
- **Encoding**: UTF-8

Required columns in order:

| Column | Description | Example |
|---|---|---|
| Datum | Transaction date | 06.10.2026 |
| ISIN | Security identifier | DE0007164600 |
| Name | Security name | SAP SE |
| Typ | Asset type | Aktie |
| Transaktion | Kauf / Verkauf / Dividende | Kauf |
| Preis | Price per share | 188,79 |
| Anzahl | Number of shares | 2,934368 |
| Gebühren | Fees | 0,00 |
| Steuern | Taxes withheld | 0,00 |
| Währung | Currency | EUR |
| Wechselkurs | Exchange rate (optional) | |

Reference: https://www.finanzfluss.de/copilot/hilfe/csv-import/

## Step-by-step workflow

### 1. Identify the input file

Ask the user which Equate export they want to convert if not already specified. The two common files are:
- `Purchase cycle summary.csv` — purchase/contribution history
- `CompletedTransactions_<id>.xlsx` — executed sells and dividends

### 2. Ask for the ISIN and stock name

The user must provide:
- **ISIN** (e.g. `DE0007164600` for SAP SE)
- **Stock name** (e.g. `SAP SE`)

Use AskUserQuestion if not provided. For SAP employees this is almost always SAP SE / DE0007164600.

### 3a. Convert purchase cycle summary

Run the bundled script:

```bash
python3 SKILL_DIR/scripts/convert_purchase_cycle.py "<input.csv>" \
  --isin "<ISIN>" --name "<Stock Name>" \
  -o "<output_path>"
```

What the script does:
- Uses the **purchase date** (not contribution date) as the transaction date
- Calculates **price per share** from `amount / shares`
- Keeps both "Your contribution" and "Matching contribution" as separate Kauf rows (so total share count is accurate)
- Converts dates from `30 Sep 2026` → `30.09.2026`
- Preserves German comma-decimal format

### 3b. Convert completed transactions

Requires `openpyxl` (`pip3 install openpyxl`).

```bash
python3 SKILL_DIR/scripts/convert_completed_transactions.py "<input.xlsx>" \
  --isin "<ISIN>" --name "<Stock Name>" \
  -o "<output_path>"
```

What the script does:
- Skips the 4 metadata rows and header row in the Equate XLSX
- Maps order types: `Sell at market price` → `Verkauf`, `Dividend` → `Dividende`
- Includes fees and taxes withheld from the source data
- Formats dates from Python datetime objects to `DD.MM.YYYY`

### 4. Verify and deliver

After conversion:
- Show the user a preview of the first few rows
- Report the total number of transactions converted
- Tell them the output file path

### 5. Optional: merge both files

If the user has both purchase cycles and completed transactions, offer to merge them into a single CSV sorted by date. This gives a complete transaction history in one upload.

## Edge cases

- **Missing ISIN**: Always ask — never hardcode a default ISIN
- **Zero shares**: Rows with zero purchased shares are skipped
- **Non-EUR currency**: The scripts default to EUR. If the user has transactions in another currency, they should provide the currency and optionally the exchange rate
- **openpyxl not installed**: The completed transactions script will print an install hint and exit
- **Empty rows**: Rows with fewer than 7 columns (purchase cycle) or non-Executed status (completed transactions) are skipped

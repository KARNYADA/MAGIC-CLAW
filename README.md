# Fee to Tally Automation System

This project automatically converts **school fee collection PDF reports** into **Tally Prime importable XML vouchers**.

The system reads a PDF fee report, processes student receipts, groups ledger entries correctly, and generates:

* Verification Excel file
* Tally XML import file

## Features

* Automatic PDF parsing
* Ledger wise grouping (no duplicate ledger entries)
* Automatic narration generation
* Error detection
* Excel verification before Tally import
* Automatic file naming based on first and last student
* One-click execution

## Folder Structure

```
Fee_Tally_System
│
├── run.py
├── RUN_SYSTEM.bat
├── tally_template.xml
├── requirements.txt
│
├── input_pdf
│
└── output
```

## Installation

Install required Python packages:

```
pip install -r requirements.txt
```

## Usage

1. Place the fee report PDF inside the **input_pdf** folder.
2. Double click **RUN_SYSTEM.bat**.
3. The system will generate:

```
output/
   StudentA_to_StudentB_IMPORT.xml
   StudentA_to_StudentB_VERIFY.xlsx
```

4. Verify the Excel file.
5. Import the XML file into **Tally Prime → Import → Vouchers**.

## Notes

* Ledger names in Tally must already exist.
* The voucher type used is **Receipt**.
* Date is currently hard coded for testing.

## Author

Karn Yadav

import pdfplumber
import pandas as pd
import re
import os
from collections import defaultdict
from jinja2 import Environment, FileSystemLoader
from datetime import datetime


INPUT_FOLDER = "input_pdf"
OUTPUT_FOLDER = "output"


def get_pdf():

    for file in os.listdir(INPUT_FOLDER):

        if file.lower().endswith(".pdf"):

            return os.path.join(INPUT_FOLDER, file)

    return None


def extract_text(pdf_path):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:

        for page in pdf.pages:

            t = page.extract_text()

            if t:
                text += t + "\n"

    return text


def parse_receipts(text):

    lines = text.split("\n")

    receipts = defaultdict(list)

    current_student = None

    student_pattern = r"^\d+\s+([A-Z ]+)$"

    receipt_pattern = r"(\d{2}-[A-Za-z]{3}-\d{4})\s+(FEE/\d{4}-\d{4}/\d+)\s+([A-Z ]+)\s+([\d,]+\.\d{2}).*-\s+(CASH|IMPS)"

    for line in lines:

        line = line.strip()

        student_match = re.match(student_pattern, line)

        if student_match:

            current_student = student_match.group(1)

            continue

        receipt_match = re.search(receipt_pattern, line)

        if receipt_match:

            date, receipt_no, ledger, amount, pay_mode = receipt_match.groups()

            amount = float(amount.replace(",", ""))

            receipts[receipt_no].append({

                "date": date,
                "ledger": ledger.strip(),
                "amount": amount,
                "pay_mode": pay_mode,
                "student": current_student

            })

    return receipts


def build_receipts(receipts):

    data = []

    students = []

    for receipt_no, rows in receipts.items():

        student = rows[0]["student"]

        students.append(student)

        date_raw = rows[0]["date"]

        pay_mode = rows[0]["pay_mode"]

        # HARD CODED DATE FOR TESTING
        # date = "20250401"
        date_obj = datetime.strptime(date_raw, "%d-%b-%Y")
        date = date_obj.strftime("%Y%m%d")
        dr_ledger = "Cash"

        if pay_mode == "IMPS":
            dr_ledger = "AXIS BANK A/C"

        ledger_totals = {}

        for r in rows:

            ledger = r["ledger"]

            amount = r["amount"]

            if ledger not in ledger_totals:
                ledger_totals[ledger] = 0

            ledger_totals[ledger] += amount

        total = sum(ledger_totals.values())

        narration = f"TOTAL AMOUNT DEPOSIT {int(total)}/- FROM {pay_mode} FROM/ NAME : {student} RECEIPT NO : {receipt_no} /DATE : {date_raw}"

        cr_ledgers = []

        for ledger, amount in ledger_totals.items():

            cr_ledgers.append({

                "Name": ledger,
                "Amount": amount

            })

        data.append({

            "Date": date,
            "ReceiptNo": receipt_no,
            "StudentName": student,
            "CrLedgers": cr_ledgers,
            "DrLedger": dr_ledger,
            "TotalAmount": total,
            "Narration": narration

        })

    return data, students


def validate(data):

    errors = []

    for r in data:

        cr_sum = sum(c["Amount"] for c in r["CrLedgers"])

        if cr_sum != r["TotalAmount"]:

            errors.append(r["ReceiptNo"])

    return errors


def generate_excel(data, name):

    rows = []

    for r in data:

        for cr in r["CrLedgers"]:

            rows.append({

                "Date": r["Date"],
                "Receipt": r["ReceiptNo"],
                "Student": r["StudentName"],
                "Ledger": cr["Name"],
                "Type": "Cr",
                "Amount": cr["Amount"],
                "Narration": r["Narration"]

            })

        rows.append({

            "Date": r["Date"],
            "Receipt": r["ReceiptNo"],
            "Student": r["StudentName"],
            "Ledger": r["DrLedger"],
            "Type": "Dr",
            "Amount": r["TotalAmount"],
            "Narration": r["Narration"]

        })

    df = pd.DataFrame(rows)

    df.to_excel(f"{OUTPUT_FOLDER}/{name}_VERIFY.xlsx", index=False)


def generate_xml(data, name):

    env = Environment(loader=FileSystemLoader("."))

    template = env.get_template("tally_template.xml")

    xml_output = template.render(receipts=data)

    with open(f"{OUTPUT_FOLDER}/{name}_IMPORT.xml", "w") as f:

        f.write(xml_output)


def main():

    pdf = get_pdf()

    if not pdf:

        print("NO PDF FOUND IN INPUT FOLDER")
        return

    print("Processing PDF:", pdf)

    text = extract_text(pdf)

    receipts = parse_receipts(text)

    data, students = build_receipts(receipts)

    errors = validate(data)

    if errors:

        print("ERROR IN RECEIPTS:", errors)

    first_student = students[0].split()[0]

    last_student = students[-1].split()[0]

    file_name = f"{first_student}_to_{last_student}"

    generate_excel(data, file_name)

    generate_xml(data, file_name)

    print("FILES CREATED SUCCESSFULLY")


if __name__ == "__main__":
    main()
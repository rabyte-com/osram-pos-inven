import pandas as pd
from decimal import Decimal
from datetime import datetime
from datetime import datetime
import os
import stat
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
run_date = datetime.now().date().strftime("%d-%m-%Y")
date1 = datetime.now().date().strftime("%y%m%d")
now1 = datetime.now().strftime("%H%M")
run_time = datetime.now().strftime("%H_%M")

date2 = datetime.now().date().strftime("%Y%m%d")
now2 = datetime.now().strftime("%H%M%S")
# ref_no = str(random.randint(100, 999)) + datetime.now().strftime("%y%m%d")
# ref_no_4_digit = first_four = ref_no[:4]


# refrence number by sequence
file_path = "seq_no.txt"
# Check if the file exists
if os.path.exists(file_path):
    # Read the saved value from the file
    with open(file_path, "r") as f:
        ref_no_4_digit = int(f.read())
else:
    # If the file doesn't exist, start with the default value
    ref_no_4_digit = 1111


def format_date(date):
    date = str(date)
    date = date[:10]
    date = date.replace("-", "")
    return date


reqfolder = f"POS_LLP"
file_name = f"{reqfolder}/RABYTE_IN POS{run_date}{run_time}.txt"
start_date = "20250901"
end_date = "20250907"


print("starting")
# Load Excel file
df = pd.read_excel(
    r"C:\Users\Priyanshu Pant\Desktop\pos and inven app\backend\uploads\d4141e8d-a464-4cc2-b2c8-a970cde3fb08.xlsx",
    engine="openpyxl",
)
df = df.fillna("")

# Helper function to safely convert strings to datetime if they match expected format
def try_parse_datetime(val):
    try:
        return datetime.strptime(val, "%Y-%m-%d %H:%M:%S")
    except:
        return val


# Convert each row
def convert_row(row):
    return tuple(
        (
            Decimal(value)
            if isinstance(value, float) and not pd.isna(value)
            else (
                try_parse_datetime(value)
                if isinstance(value, str) and value.count("-") >= 2 and ":" in value
                else None if pd.isna(value) else value
            )
        )
        for value in row
    )


# Convert to list of tuples
data = [convert_row(row) for row in df.values.tolist()]

po_dict = {}


# Remove unwanted characters from the data
def clean_field(field):
    if isinstance(field, str):
        field = re.sub(r"(,\s*){2,}", "", field)
        field = re.sub(r"\s+", " ", field).strip()
    return field


if len(data) == 0:
    print("🔴🔴 No data available")
else:
    print("✅✅ Data fetched ✅✅\n")
    for pos in data:

        invoice_no = pos[3]
        # print("\n🔴Invoice No", invoice_no)
        line_data = {
            "int_cust_code": pos[5],
            "int_cust_name": pos[6],
            "int_street": pos[7],
            "int_city": pos[12],
            "int_postal": pos[11],
            "int_country": pos[10],
            "invoice_date": pos[4],
            "item_code": pos[14],
            "qty": pos[17],
            "price": pos[18],
            "proj_name": pos[32],
            "cust_po": pos[21],
            "quote_no": pos[39],
            "currency": pos[19],
            "line_data": pos[13],
            "disti_cust_no": pos[31],
            "project_no": pos[33],
            "disti_cust_code": pos[38],
            "end_cust_code": pos[23],
            "end_cust_name": pos[24],
            "end_street": pos[25],
            "end_city": pos[30],
            "end_postal": pos[29],
            "end_country": pos[28],
            "end_state": pos[27],
            "purchase_price": pos[37],
            "state": pos[9],
        }
        if invoice_no not in po_dict:
            po_dict[invoice_no] = []

        if line_data not in po_dict[invoice_no]:
            po_dict[invoice_no].append(line_data)

        # print("\n🟡PO Dictionary", po_dict["RTIN2425005342"])

        if not os.path.exists(reqfolder):
            os.makedirs(reqfolder)
            os.chmod(reqfolder, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
    count = 0
    with open(file_name, "a") as file:
        file.write(f"UNA:+.? '\n")
        file.write(
            f"UNB+UNOC:3+RabyteIN:ZZ+OSRAMOSPEN+{date1}:{now1}+{ref_no_4_digit}++SLSRPT'\n"
        )
        file.write(f"UNH+{ref_no_4_digit}00001+SLSRPT:D:97A:ED:EDSR03'\n")
        file.write(f"BGM+RES+{date2}{now2}+9'\n")
        file.write(f"DTM+137:{date2}:102'\n")
        file.write(f"DTM+90:{start_date}:102'\n")
        file.write(f"DTM+91:{end_date}:102'\n")
        file.write(f"NAD+BY+RabyteIN::92'\n")
        file.write(f"NAD+DB+520252::91'\n")
        file.write(f"CUX+2:USD:4'\n")
        file.write(f"CUX+2:USD:9'\n")
        count += 10
        index = 0

        for invoice_no, line_details in po_dict.items():
            cust_code = line_details[0]["int_cust_code"]
            cust_name = line_details[0]["int_cust_name"]
            street = line_details[0]["int_street"]
            post_code = line_details[0]["int_postal"]
            country = line_details[0]["int_country"]
            city = line_details[0]["int_city"]
            state = line_details[0]["state"]

            # Clean up the data to remove any single quotes
            cust_name = cust_name.replace("'", "")
            street = street.replace("'", "")
            city = str(city).replace("'", "")
            country = country.replace("'", "")

            # remove any extra commas and extra spaces
            cust_name = clean_field(cust_name)
            street = clean_field(street)
            city = clean_field(city)
            country = clean_field(country)

            # file.write(f"DOC+380'\n")
            # file.write(
            #     f"NAD+PC+{cust_code}::92++{cust_name}+{street}+{city}+{state}+{post_code}+{country}'\n"
            # )

            for (
                po_details
            ) in (
                line_details
            ):  # Iterate over each line entry for the current invoice_no
                doc_num = invoice_no
                invoice_date = format_date(po_details["invoice_date"])
                item_code = po_details["item_code"]
                qty = po_details["qty"]
                price = po_details["price"]
                proj_name = po_details["proj_name"]
                cust_po = po_details["cust_po"]
                quote_no = po_details["quote_no"]
                currency = po_details["currency"]
                end_cust_name = po_details["end_cust_name"]
                disti_cust_no = po_details["disti_cust_no"]
                project_no = po_details["project_no"]
                disti_cust_code = po_details["disti_cust_code"]
                end_cust_code = po_details["end_cust_code"]
                end_cust_name = po_details["end_cust_name"]
                end_street = po_details["end_street"]
                end_city = po_details["end_city"]
                end_postal = po_details["end_postal"]
                end_country = po_details["end_country"]
                end_state = po_details["end_state"]
                purchase_price = po_details["purchase_price"]

                # Clean up the data to remove any single quotes
                end_cust_name = end_cust_name.replace("'", "") if end_cust_name else ""
                end_street = end_street.replace("'", "") if end_street else ""
                end_city = end_city.replace("'", "") if end_city else ""
                end_state = str(end_state).replace("'", "") if end_state else ""
                end_country = end_country.replace("'", "") if end_country else ""
                cust_po = str(cust_po).replace("'", "") if cust_po is not None else ""

                quote_no = str(quote_no).replace("'", "") if quote_no else ""

                # remove any extra commas and extra spaces
                end_cust_name = clean_field(end_cust_name)
                end_street = clean_field(end_street)
                end_city = clean_field(end_city)
                end_state = clean_field(end_state)
                end_country = clean_field(end_country)
                cust_po = clean_field(cust_po)
                quote_no = clean_field(quote_no)

                index += 1
                file.write(f"DOC+380'\n")
                file.write(f"NAD+PC+{cust_code}::92++{cust_name}+{street}+{city}+{state}+{post_code}+{country}'\n")
                file.write(f"LIN+{index}+114+{item_code}:VP::91'\n")
                file.write(f"QTY+1:{qty}:PCE'\n")
                price = float(purchase_price) if purchase_price.strip() else 0.0
                file.write(f"PRI+AAA:{round(price, 6)}:DIS::1:PCE'\n")

                file.write(f"PRI+AAA:{round(price, 6)}:RES::1:PCE'\n")
                file.write(f"RFF+DM:{doc_num}:041'\n")
                file.write(f"DTM+171:{invoice_date}:102'\n")
                file.write(f"RFF+PR:{proj_name}'\n")
                file.write(f"RFF+PL:{project_no}'\n")
                file.write(f"RFF+DC:DC'\n")
                file.write(f"RFF+ON:{cust_po}'\n")
                file.write(f"RFF+QN:{quote_no}'\n")
                file.write(f"RFF+EC:{disti_cust_no}'\n")
                file.write(f"RFF+SC:{disti_cust_code}'\n")
                file.write(
                    f"NAD+MA+{end_cust_code}::92++{end_cust_name}+{end_street}+{end_city}+{end_state}+{end_postal}+{end_country}'\n"
                )
                count += 16

        file.write(f"UNT+{count}+{ref_no_4_digit}00001'\n")
        file.write(f"UNZ+{index}+{ref_no_4_digit}'\n")
        ref_no_4_digit += 1

with open(file_path, "w") as f:
    f.write(str(ref_no_4_digit))

print("🟢🟢 Done exporting!!")

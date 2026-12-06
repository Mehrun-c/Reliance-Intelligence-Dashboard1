
import requests
import csv
from bs4 import BeautifulSoup
from pathlib import Path
from collections import Counter

PAGE_URL = (
    "https://www.ril.com/investors/"
    "subsidiaries-associates/"
    "major-subsidiaries-associates-list"
)

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

print("Connecting to Reliance subsidiaries webpage...")

response = requests.get(
    PAGE_URL,
    headers=headers,
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(
    response.text,
    "html.parser"
)

print("Website downloaded successfully!")

# Store extracted company records
companies = []

# Track duplicate records
seen = set()

# Find custom table containers
tables = soup.select(
    ".custom-table .table_holder"
)

print("Custom tables found:", len(tables))

# Extract company names and relationships
for table in tables:

    relationship = None

    rows = table.select(".table-row")

    for row in rows:

        column = row.select_one(".table-column")

        if column is None:
            continue

        text = column.get_text(" ", strip=True)

        text = " ".join(text.split())

        if not text:
            continue

        classes = row.get("class", [])

        # Identify relationship category
        if "table-header" in classes:

            heading = text.lower()

            if heading == "name of the subsidiary":

                relationship = "Subsidiary"

            elif "associate/joint venture" in heading:

                relationship = "Associate/Joint Venture"

            else:

                relationship = None

            continue

        # Skip rows without a valid category
        if relationship is None:
            continue

        # Prevent duplicate records
        key = (text.casefold(), relationship)

        if key in seen:
            continue

        seen.add(key)

        # Store company information
        companies.append({
            "company_name": text,
            "relationship_type": relationship,
            "description": "",
            "source_url": PAGE_URL
        })


# Count companies by relationship
counts = Counter(
    company["relationship_type"]
    for company in companies
)

# Validate extraction before saving
if not companies:

    raise ValueError(
        "No company records extracted."
    )

if not counts["Subsidiary"]:

    raise ValueError(
        "No subsidiaries extracted."
    )

if not counts["Associate/Joint Venture"]:

    raise ValueError(
        "No associates or joint ventures extracted."
    )


# Create data folder
Path("data").mkdir(exist_ok=True)

output_file = "data/subsidiaries.csv"

# Save extracted records
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "company_name",
            "relationship_type",
            "description",
            "source_url"
        ]
    )

    writer.writeheader()
    writer.writerows(companies)


# Display sample records
print("\n========== SAMPLE SUBSIDIARIES ==========")

subsidiaries = [
    company for company in companies
    if company["relationship_type"] == "Subsidiary"
]

for company in subsidiaries[:10]:

    print(company["company_name"])


print("\n========== SAMPLE ASSOCIATES / JOINT VENTURES ==========")

associates = [
    company for company in companies
    if company["relationship_type"] == "Associate/Joint Venture"
]

for company in associates[:10]:

    print(company["company_name"])


# Display final summary
print("\n========== EXTRACTION SUMMARY ==========")

print("Total subsidiaries:", counts["Subsidiary"])

print(
    "Total associates/joint ventures:",
    counts["Associate/Joint Venture"]
)

print("Total companies extracted:", len(companies))

print("CSV saved successfully:", output_file)

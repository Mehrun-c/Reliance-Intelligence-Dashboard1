
import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from pathlib import Path

# Official subsidiaries webpage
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

results = []

# Extract webpage title
print("\n--- PAGE TITLE ---")

if soup.title:

    title = soup.title.get_text(strip=True)

    print(title)

    results.append("PAGE TITLE:\n" + title)

# Extract headings
print("\n--- HEADINGS ---")

headings = []

for heading in soup.find_all(
    ["h1", "h2", "h3", "h4"]
):

    text = heading.get_text(" ", strip=True)

    if text:
        print(text)
        headings.append(text)

results.append(
    "HEADINGS:\n" + "\n".join(headings)
)

# Find HTML tables
print("\n--- HTML TABLES ---")

tables = soup.find_all("table")

print("Total tables found:", len(tables))

results.append(
    f"Total tables found: {len(tables)}"
)

for index, table in enumerate(tables, start=1):

    print(f"\nTable {index}")

    results.append(f"\nTable {index}")

    for row in table.find_all("tr"):

        cells = row.find_all(["th", "td"])

        values = [
            cell.get_text(" ", strip=True)
            for cell in cells
        ]

        row_text = " | ".join(values)

        print(row_text)

        results.append(row_text)

# Find downloadable PDF documents
print("\n--- PDF LINKS ---")

pdf_links = set()

for link in soup.find_all("a", href=True):

    full_url = urljoin(
        PAGE_URL,
        link["href"]
    )

    link_text = link.get_text(
        " ",
        strip=True
    )

    if ".pdf" in full_url.lower():

        if full_url not in pdf_links:

            pdf_links.add(full_url)

            entry = f"{link_text} -> {full_url}"

            print(entry)

            results.append(entry)

print("\nTotal PDF links found:", len(pdf_links))

# Extract complete webpage text
page_text = soup.get_text(" ", strip=True)

page_text = re.sub(r"\s+", " ", page_text)

print("\n--- PAGE TEXT PREVIEW ---")

print(page_text[:15000])

results.append(
    "\nFULL PAGE TEXT:\n" + page_text
)

# Save inspection results
Path("data").mkdir(exist_ok=True)

output_file = Path(
    "data/subsidiaries_inspection.txt"
)

output_file.write_text(
    "\n".join(results),
    encoding="utf-8"
)

print("\n========================================")
print("Subsidiaries webpage inspection completed!")
print("Results saved to:", output_file)
print("========================================")

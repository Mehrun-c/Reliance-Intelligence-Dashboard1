
import csv
import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Official Reliance businesses webpage
PAGE_URL = "https://www.ril.com/businesses"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

print("Connecting to Reliance businesses webpage...")

response = requests.get(
    PAGE_URL,
    headers=headers,
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("Website downloaded successfully!")

# Extract and clean webpage text
page_text = soup.get_text(" ", strip=True)

page_text = re.sub(r"\s+", " ", page_text)

# Locate the main business section
start_marker = "Home Businesses Our Businesses"

start = page_text.find(start_marker)

if start == -1:
    raise ValueError("Business section not found.")

business_text = page_text[start + len(start_marker):]

# Remove footer content
business_text = business_text.split(
    "Subscribe to our news alerts"
)[0].strip()

# Business names identified during webpage inspection
segment_names = [
    "Energy",
    "Petrochemicals",
    "Retail",
    "Digital Services-Jio",
    "New Energy & New Materials",
    "Media & Entertainment"
]

# Extract official business links
business_links = []

for link in soup.find_all("a", href=True):

    link_text = link.get_text(" ", strip=True)

    if link_text.lower() == "explore":

        full_url = urljoin(PAGE_URL, link["href"])

        if "/businesses/" in full_url:

            if full_url not in business_links:
                business_links.append(full_url)

# Separate individual business sections
sections = re.split(
    r"\bexplore\b",
    business_text,
    flags=re.IGNORECASE
)

records = []

# Extract business names and descriptions
for section in sections:

    section = section.strip()

    if not section:
        continue

    for name in segment_names:

        if section.startswith(name + " "):

            description = section[len(name):].strip()

            records.append({
                "segment_name": name,
                "description": description,
                "source_url": ""
            })

            break

# Validate extracted records
if not records:
    raise ValueError("No business segments extracted.")

if len(records) != len(business_links):

    raise ValueError(
        f"Found {len(records)} business segments "
        f"but {len(business_links)} links."
    )

if len(records) != len(segment_names):
    raise ValueError("Some business segments are missing.")

# Match business segments with their official links
for record, url in zip(records, business_links):

    record["source_url"] = url

# Create data folder if necessary
os.makedirs("data", exist_ok=True)

output_file = "data/business_segments.csv"

columns = [
    "segment_name",
    "description",
    "source_url"
]

# Save extracted data into CSV
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=columns
    )

    writer.writeheader()
    writer.writerows(records)

# Display extracted results
print("\n========== BUSINESS EXTRACTION ==========")

for record in records:

    print("\nBusiness:", record["segment_name"])
    print("Description:", record["description"])
    print("Source:", record["source_url"])

print("\nTotal business segments extracted:", len(records))

print("CSV saved successfully:", output_file)

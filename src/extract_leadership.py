
import csv
import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Official Reliance website
PAGE_URL = "https://www.ril.com/about/board-of-directors"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

print("Connecting to Reliance website...")

response = requests.get(
    PAGE_URL,
    headers=headers,
    timeout=30
)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("Website downloaded successfully!")

# Extract complete webpage text
page_text = soup.get_text(" ", strip=True)

# Remove navigation and footer content
start = page_text.find(
    "Board of Directors Board of Directors"
)

if start == -1:
    raise ValueError("Board section not found.")

board_text = page_text[start:]

board_text = board_text.split(
    "Subscribe to our news alerts"
)[0]

# Find names and designations automatically
pattern = (
    r"([A-Z][A-Za-z.\s]+?)\s+"
    r"(Chairman & Managing Director(?:, RIL)?|"
    r"Non-Executive Director|"
    r"Executive Director|"
    r"Independent Director)\b"
)

# Extract official profile links
profile_links = []

for link in soup.find_all("a", href=True):

    link_text = link.get_text(" ", strip=True)

    if link_text.lower() == "read more":

        url = urljoin(PAGE_URL, link["href"])

        if (
            "/about/board-of-directors/" in url
            or "/about/chairman-managing-director" in url
        ):
            url = url.replace("http://", "https://", 1)

            if url not in profile_links:
                profile_links.append(url)

# Separate each leadership entry
sections = re.split(
    r"\bread more\b",
    board_text,
    flags=re.IGNORECASE
)

records = []

for section in sections:

    # Clean the first member's introductory heading
    section = re.sub(
        r"^Board of Directors Board of Directors Mukesh Ambani\s*",
        "",
        section.strip()
    )

    match = re.match(pattern, section)

    if match:

        name = match.group(1).strip()
        designation = match.group(2).strip()

        records.append({
            "name": name,
            "designation": designation,
            "department": "",
            "linkedin_url": "",
            "source_url": ""
        })

# Validate records before saving
if not records:
    raise ValueError("No board members extracted.")

if len(records) != len(profile_links):
    raise ValueError(
        f"Found {len(records)} members but "
        f"{len(profile_links)} profile links. "
        "Please check the webpage structure."
    )

# Match members with profile links in page order
for member, url in zip(records, profile_links):
    member["source_url"] = url

# Create data folder
os.makedirs("data", exist_ok=True)

output_file = "data/leadership.csv"

columns = [
    "name",
    "designation",
    "department",
    "linkedin_url",
    "source_url"
]

# Save data into CSV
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

# Display extracted information
print("\n========== LEADERSHIP EXTRACTION ==========")

for member in records:

    print("\nName:", member["name"])
    print("Designation:", member["designation"])
    print("Profile:", member["source_url"])

print("\nTotal members extracted:", len(records))
print("CSV saved successfully:", output_file)

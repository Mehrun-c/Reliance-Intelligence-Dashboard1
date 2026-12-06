
import csv
import requests
import time
from datetime import date
from pathlib import Path
from bs4 import BeautifulSoup

BASE_URL = "https://www.ril.com"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

# Official sources used in our project
sources = [
    {
        "path": "/about",
        "information": "Company name, industry and motto"
    },
    {
        "path": "/about/founder-chairman",
        "information": "Founder information"
    },
    {
        "path": "/about/chairman-managing-director",
        "information": "Chairman information"
    },
    {
        "path": "/contact-us",
        "information": "Corporate office, email and phone"
    },
    {
        "path": "/about/board-of-directors",
        "information": "Board members and designations"
    },
    {
        "path": "/businesses",
        "information": "Business segments and descriptions"
    },
    {
        "path": (
            "/investors/subsidiaries-associates/"
            "major-subsidiaries-associates-list"
        ),
        "information": "Subsidiaries, associates and joint ventures"
    }
]

records = []
failed_sources = []

print("========== SOURCE VERIFICATION ==========")

# Visit each official source
for source in sources:

    url = BASE_URL + source["path"]

    print("\nChecking:", url)

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Extract official webpage title
        source_name = (
            soup.title.get_text(" ", strip=True)
            if soup.title
            else url
        )

        # Record source information
        records.append({
            "source_name": source_name,
            "website_url": url,
            "information_collected": source["information"],
            "date_accessed": date.today().isoformat()
        })

        print("Status: Verified")
        print("Source:", source_name)
        print("Information:", source["information"])

    except requests.RequestException as error:

        print("Status: Failed")
        print("Error:", error)

        failed_sources.append(url)

    # Wait before visiting another webpage
    time.sleep(2)


# Validate all sources before saving
if failed_sources:

    print("\nFailed sources:", failed_sources)

    raise RuntimeError(
        "Some sources could not be verified. "
        "Please check the errors and try again."
    )


# Create data folder
Path("data").mkdir(exist_ok=True)

output_file = "data/sources.csv"

# Save source records
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "source_name",
            "website_url",
            "information_collected",
            "date_accessed"
        ]
    )

    writer.writeheader()
    writer.writerows(records)


# Display final summary
print("\n========== SOURCE TRACKING SUMMARY ==========")

print("Total sources checked:", len(sources))

print("Successfully verified:", len(records))

print("Failed sources:", len(failed_sources))

print("Date accessed:", date.today().isoformat())

print("CSV saved successfully:", output_file)


import csv
import re
import time
import requests
from bs4 import BeautifulSoup
from pathlib import Path

BASE_URL = "https://www.ril.com"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

# Function to download a webpage
def get_page(path):

    url = BASE_URL + path

    print("Downloading:", url)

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

    time.sleep(2)

    return soup


# Function to clean webpage text
def clean_text(soup):

    text = soup.get_text(" ", strip=True)

    return re.sub(r"\s+", " ", text)


# Function to extract a matching text pattern
def extract_value(pattern, text):

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    return ""


# Download official webpages
about = get_page("/about")

founder_page = get_page(
    "/about/founder-chairman"
)

chairman_page = get_page(
    "/about/chairman-managing-director"
)

contact_page = get_page("/contact-us")


# Convert webpage content into clean text
about_text = clean_text(about)

contact_text = clean_text(contact_page)


# Extract company name
company_name = extract_value(
    r"About (.*?) -",
    about.title.get_text(strip=True)
)


# Extract founder from webpage title
founder = extract_value(
    r"Founder Chairman\s*-\s*(.+)",
    founder_page.title.get_text(strip=True)
)


# Extract chairman from webpage title
chairman = extract_value(
    r"Chairman & Managing Director\s*-\s*(.+)",
    chairman_page.title.get_text(strip=True)
)


# Extract business activities
industry = extract_value(
    r"Reliance.s activities span (.*?)\.",
    about_text
)


# Extract company motto
motto = extract_value(
    r"Our motto [“\"](.*?)[”\"]",
    about_text
)


# Extract corporate office address
corporate_office = extract_value(
    r"Corporate office Reliance Industries Limited (.*?) info@",
    contact_text
)


# Extract official email
email = extract_value(
    r"Corporate office.*?([\w.+-]+@[\w.-]+\.\w+)",
    contact_text
)


# Extract contact number
phone = extract_value(
    r"Corporate office.*?(\+91[\d-]+)",
    contact_text
)


# Organize extracted information
company = {
    "company_name": company_name,
    "industry": industry,
    "founder": founder,
    "chairman": chairman,
    "registered_office": "",
    "corporate_office": corporate_office,
    "website": BASE_URL,
    "motto": motto,
    "email": email,
    "phone": phone
}


# Validate important fields
required_fields = [
    "company_name",
    "industry",
    "founder",
    "chairman",
    "corporate_office",
    "motto",
    "email",
    "phone"
]

for field in required_fields:

    if not company[field]:

        raise ValueError(
            f"Unable to extract: {field}"
        )


# Create data folder
Path("data").mkdir(exist_ok=True)

output_file = "data/company_profile.csv"


# Save company information
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(company.keys())
    )

    writer.writeheader()
    writer.writerow(company)


# Display extracted information
print("\n========== COMPANY PROFILE EXTRACTION ==========")

for key, value in company.items():

    label = key.replace("_", " ").title()

    print(f"{label}: {value or 'Not verified'}")


print("\nTotal company records extracted: 1")

print("CSV saved successfully:", output_file)

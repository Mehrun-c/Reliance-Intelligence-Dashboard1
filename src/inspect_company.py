
import requests
import re
import time
from bs4 import BeautifulSoup
from pathlib import Path

# Official webpages to inspect
pages = {
    "Company Overview": "https://www.ril.com/about",
    "Founder": "https://www.ril.com/about/founder-chairman",
    "Chairman": "https://www.ril.com/about/chairman-managing-director",
    "Contact Information": "https://www.ril.com/contact-us"
}

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

# Store inspection results
results = []

# Visit each webpage automatically
for page_name, url in pages.items():

    print("\n" + "=" * 60)
    print("INSPECTING:", page_name)
    print("URL:", url)
    print("=" * 60)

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

        # Extract page title
        title = (
            soup.title.get_text(strip=True)
            if soup.title
            else "No title found"
        )

        print("\n--- PAGE TITLE ---")
        print(title)

        # Extract headings
        print("\n--- HEADINGS ---")

        headings = []

        for heading in soup.find_all(
            ["h1", "h2", "h3", "h4"]
        ):

            text = heading.get_text(" ", strip=True)

            if text:
                headings.append(text)
                print(text)

        # Extract and clean webpage text
        page_text = soup.get_text(" ", strip=True)

        page_text = re.sub(
            r"\s+",
            " ",
            page_text
        )

        print("\n--- PAGE TEXT PREVIEW ---")
        print(page_text[:12000])

        # Store full inspection result
        results.append(
            f"\nPAGE: {page_name}\n"
            f"URL: {url}\n"
            f"TITLE: {title}\n"
            f"HEADINGS: {headings}\n"
            f"TEXT: {page_text}\n"
        )

    except requests.RequestException as error:

        print("Error:", error)

        results.append(
            f"\nPAGE: {page_name}\n"
            f"ERROR: {error}\n"
        )

    # Wait before requesting the next webpage
    time.sleep(2)

# Save inspection results
Path("data").mkdir(exist_ok=True)

output_file = Path("data/company_inspection.txt")

output_file.write_text(
    "\n".join(results),
    encoding="utf-8"
)

print("\n" + "=" * 60)
print("Company webpage inspection completed!")
print("Results saved to:", output_file)
print("=" * 60)

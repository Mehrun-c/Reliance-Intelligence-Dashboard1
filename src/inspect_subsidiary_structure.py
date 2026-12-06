
import requests
from bs4 import BeautifulSoup
from pathlib import Path

PAGE_URL = (
    "https://www.ril.com/investors/"
    "subsidiaries-associates/"
    "major-subsidiaries-associates-list"
)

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

soup = BeautifulSoup(
    response.text,
    "html.parser"
)

print("Website downloaded successfully!")

# Save original HTML
Path("data").mkdir(exist_ok=True)

Path("data/subsidiaries_page.html").write_text(
    response.text,
    encoding="utf-8"
)

# Sample company names for HTML inspection
samples = [
    "Name of the Subsidiary",
    "7-India Convenience Retail Limited",
    "Aaidea Solutions Limited",
    "Jio Platforms Limited",
    "Reliance Retail Limited",
    "NAME OF THE ASSOCIATE/JOINT VENTURE",
    "Alok Industries Limited",
    "India Gas Solutions Private Limited"
]

results = []

for sample in samples:

    print("\n" + "=" * 60)
    print("SEARCHING:", sample)
    print("=" * 60)

    results.append(
        "\nSEARCHING: " + sample
    )

    matches = soup.find_all(
        string=lambda text: (
            text and text.strip().lower()
            == sample.lower()
        )
    )

    if not matches:

        print("Exact text not found.")

        results.append("Exact text not found.")

        continue

    for match in matches:

        element = match.parent

        # Inspect element and its parent elements
        for level in range(4):

            if element is None:
                break

            details = (
                f"\nLevel: {level}\n"
                f"HTML Tag: {element.name}\n"
                f"Classes: {element.get('class')}\n"
                f"HTML:\n{str(element)[:2500]}"
            )

            print(details)

            results.append(details)

            element = element.parent

# Save HTML structure inspection
output_file = Path(
    "data/subsidiary_structure.txt"
)

output_file.write_text(
    "\n".join(results),
    encoding="utf-8"
)

print("\n========================================")
print("HTML structure inspection completed!")
print("Results saved to:", output_file)
print("========================================")

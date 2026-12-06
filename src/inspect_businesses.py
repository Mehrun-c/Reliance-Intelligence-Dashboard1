
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = "https://www.ril.com/businesses"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

print("Connecting to Reliance businesses webpage...")

response = requests.get(
    url,
    headers=headers,
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("Website downloaded successfully!")

# Display webpage title
print("\n--- PAGE TITLE ---")

if soup.title:
    print(soup.title.get_text(strip=True))

# Display webpage headings
print("\n--- ALL HEADINGS ---")

for heading in soup.find_all(["h1", "h2", "h3", "h4"]):
    print(heading.get_text(" ", strip=True))

# Display business-related links
print("\n--- BUSINESS LINKS ---")

seen_links = set()

for link in soup.find_all("a", href=True):

    text = link.get_text(" ", strip=True)
    full_url = urljoin(url, link["href"])

    if "/businesses/" in full_url and text:

        if (text, full_url) not in seen_links:

            print(text, "->", full_url)
            seen_links.add((text, full_url))

# Display webpage content
print("\n--- PAGE TEXT PREVIEW ---")

page_text = soup.get_text(" ", strip=True)

print(page_text[:15000])

print("\nBusiness webpage inspection completed!")

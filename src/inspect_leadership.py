
import requests
from bs4 import BeautifulSoup

url = "https://www.ril.com/about/board-of-directors"

headers = {
    "User-Agent": "RelianceResearchProject/1.0"
}

response = requests.get(
    url,
    headers=headers,
    timeout=20
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("PAGE TITLE:")
print(soup.title.get_text(strip=True) if soup.title else "No title found")

print("\n--- ALL HEADINGS ---")

for heading in soup.find_all(["h1", "h2", "h3", "h4"]):
    print(heading.get_text(" ", strip=True))

print("\n--- POSSIBLE LEADERSHIP LINKS ---")

for link in soup.find_all("a", href=True):
    text = link.get_text(" ", strip=True)

    if text:
        print(text, "->", link["href"])

print("\n--- PAGE TEXT PREVIEW ---")

page_text = soup.get_text(" ", strip=True)

print(page_text[:5000])

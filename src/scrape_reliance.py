
import requests
from bs4 import BeautifulSoup
import os
from urllib.robotparser import RobotFileParser

# Official Reliance Board of Directors webpage
url = "https://www.ril.com/about/board-of-directors"

# Our browser identity
headers = {
    "User-Agent": "RelianceResearchProject/1.0 (educational research)"
}

# Step 1: Check the website's robots.txt rules
robots_url = "https://www.ril.com/robots.txt"

robots = RobotFileParser()
robots.set_url(robots_url)

try:
    robots.read()

    if not robots.can_fetch(headers["User-Agent"], url):
        print("Scraping is not permitted for this URL.")
        raise SystemExit

except Exception as error:
    print("Could not verify robots.txt:", error)
    raise SystemExit

# Step 2: Download the webpage
try:
    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    print("Website accessed successfully!")
    print("Status code:", response.status_code)

except requests.RequestException as error:
    print("Unable to access website:", error)
    raise SystemExit

# Step 3: Read the webpage
soup = BeautifulSoup(response.text, "html.parser")

# Step 4: Extract webpage headings
headings = soup.find_all(["h1", "h2", "h3", "h4"])

print("\n--- Webpage headings ---")

for heading in headings:
    text = heading.get_text(" ", strip=True)

    if text:
        print(text)

# Step 5: Save the downloaded HTML
os.makedirs("data", exist_ok=True)

with open("data/reliance_board.html", "w", encoding="utf-8") as file:
    file.write(response.text)

# Step 6: Save extracted headings
with open("data/scraping_preview.txt", "w", encoding="utf-8") as file:
    for heading in headings:
        text = heading.get_text(" ", strip=True)

        if text:
            file.write(text + "\n")

print("\nScraping completed!")
print("HTML and extracted headings saved inside data folder.")


import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Locate the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load the secret API key
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")

# Check whether API key exists
if not api_key:
    raise ValueError("Gemini API key not found.")

print("API key loaded successfully!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Use the model recommended by Google
model_name = "gemini-3.5-flash-lite"

print("Selected AI model:", model_name)

print("\nSending test message to Gemini...")

# Send a test prompt
response = client.models.generate_content(
    model=model_name,
    contents=(
        "Explain what business intelligence is "
        "in two simple sentences."
    )
)

# Check the AI response
if not response.text:
    raise RuntimeError("AI returned an empty response.")

# Display AI-generated response
print("\n========== AI RESPONSE ==========")

print(response.text)

print("\nGemini API connection successful!")

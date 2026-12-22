import os
from dotenv import load_dotenv
load_dotenv()
from google import genai
print("KEY:", os.getenv("GEMINI_API_KEY")[:10])
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
r = client.models.generate_content(model="gemini-2.0-flash", contents="Hi")
print("SUCCESS:", r.text)
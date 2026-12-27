import os
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

print("--- 1. Groq (openai/gpt-oss-120b) Testi ---")
try:
    client = Groq(api_key=groq_key)
    cevap = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": "Sadece şu cümleyi yaz: 'Groq bağlantısı başarılı, Türkçe yanıt verebiliyorum!'"
            }
        ]
    )
    print("Model Cevabı:", cevap.choices[0].message.content.strip())
except Exception as e:
    print("Groq Hatası:", e)

print("\n--- 2. Tavily Arama Testi ---")
try:
    tavily = TavilyClient(api_key=tavily_key)
    sonuc = tavily.search(query="D vitamini eksikliği belirtileri", max_results=1)
    print("Tavily İlk Sonuç:", sonuc["results"][0]["title"])
except Exception as e:
    print("Tavily Hatası:", e)
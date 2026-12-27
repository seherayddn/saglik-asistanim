# arama.py
# Güvenilir Tıp Sitelerinde (Beyaz Liste) Online Arama Motoru (Tavily + DuckDuckGo Yedekli)

import os
from dotenv import load_dotenv
from tavily import TavilyClient
from ddgs import DDGS
import config

load_dotenv()
tavily_key = os.getenv("TAVILY_API_KEY")
tavily_client = TavilyClient(api_key=tavily_key) if tavily_key else None


def _tavily_ile_ara(sorgu: str, maks_sonuc: int = 5) -> list:
    """Yalnızca config.py içindeki güvenilir tıp sitelerinde Tavily ile arama yapar."""
    if not tavily_client:
        raise ValueError("TAVILY_API_KEY bulunamadı.")

    yanit = tavily_client.search(
        query=sorgu,
        search_depth="basic",
        max_results=maks_sonuc,
        include_domains=config.TUM_GUVENILIR_KAYNAKLAR,
    )

    sonuclar = []
    for oge in yanit.get("results", []):
        sonuclar.append({
            "baslik": oge.get("title", "Başlıksız Kaynak"),
            "url": oge.get("url", ""),
            "icerik": oge.get("content", ""),
            "motor": "Tavily",
        })
    return sonuclar


def _duckduckgo_ile_ara(sorgu: str, maks_sonuc: int = 5) -> list:
    """Tavily hata verirse veya sonuç dönmezse devreye giren ücretsiz yedek arama."""
    filtre = "(site:saglik.gov.tr OR site:acibadem.com.tr OR site:memorial.com.tr OR site:medicana.com.tr OR site:mayoclinic.org)"
    tam_sorgu = f"{sorgu} {filtre}"

    sonuclar = []
    with DDGS() as ddgs:
        ham_sonuclar = list(ddgs.text(tam_sorgu, max_results=maks_sonuc))
        for oge in ham_sonuclar:
            sonuclar.append({
                "baslik": oge.get("title", "Başlıksız Kaynak"),
                "url": oge.get("href", ""),
                "icerik": oge.get("body", ""),
                "motor": "DuckDuckGo (Yedek)",
            })
    return sonuclar


def guvenilir_kaynaklarda_ara(sorgu: str, maks_sonuc: int = 5) -> list:
    """
    Önce Tavily ile beyaz listedeki güvenilir kaynaklarda arama yapar.
    Hata veya boş sonuç durumunda otomatik olarak DuckDuckGo yedeğine geçer.
    """
    try:
        sonuclar = _tavily_ile_ara(sorgu, maks_sonuc=maks_sonuc)
        if sonuclar:
            return sonuclar
    except Exception as e:
        print(f"[Uyarı - Tavily]: {e} -> DuckDuckGo yedeğine geçiliyor...")

    try:
        return _duckduckgo_ile_ara(sorgu, maks_sonuc=maks_sonuc)
    except Exception as e:
        print(f"[Uyarı - DuckDuckGo]: {e}")
        return []


# Bu dosya doğrudan çalıştırıldığında kendi testini yapar
if __name__ == "__main__":
    test_sorgusu = "D vitamini eksikliği belirtileri nelerdir?"
    print(f"--- Güvenilir Kaynak Araması Testi ---\nSorgu: {test_sorgusu}\n")

    bulunanlar = guvenilir_kaynaklarda_ara(test_sorgusu, maks_sonuc=3)
    if not bulunanlar:
        print("Sonuç bulunamadı.")
    else:
        for i, sonuc in enumerate(bulunanlar, 1):
            print(f"{i}. [{sonuc['motor']}] {sonuc['baslik']}")
            print(f"   Link   : {sonuc['url']}")
            print(f"   Özet   : {sonuc['icerik'][:150]}...\n")
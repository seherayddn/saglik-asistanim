# ses.py
# Groq Whisper modeli ile Türkçe ses-metin (Speech-to-Text) dönüştürme modülü

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

ANA_SES_MODELI = "whisper-large-v3-turbo"
YEDEK_SES_MODELI = "whisper-large-v3"

# Tıbbi terimlerin daha doğru yazılması için model ipucu
TIBBI_IPUCU = (
    "Türkçe sağlık sorusu. Hastalık belirtileri, acil durum, göğüs ağrısı, "
    "nefes darlığı, tansiyon, baş ağrısı, karın ağrısı, kan tahlili, ilaç, ilk yardım."
)

# Whisper'ın sessiz kayıtlarda üretebildiği bilinen sahte kalıplar
SESSIZLIK_KALIBI = {
    "altyazı m.k.",
    "altyazı m.k",
    "altyazı",
    "izlediğiniz için teşekkürler.",
    "izlediğiniz için teşekkürler",
    "abone olmayı unutmayın.",
    "abone olmayı unutmayın",
    "teşekkürler.",
    "teşekkürler",
}


def sesi_metne_cevir(ses_verisi: bytes, dosya_adi: str = "kayit.wav") -> str:
    """Verilen ses baytlarını Groq Whisper API ile Türkçe metne çevirir."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY bulunamadı. Lütfen .env dosyasını kontrol edin.")

    client = Groq(api_key=api_key)

    for model_adi in (ANA_SES_MODELI, YEDEK_SES_MODELI):
        try:
            sonuc = client.audio.transcriptions.create(
                file=(dosya_adi, ses_verisi),
                model=model_adi,
                language="tr",
                prompt=TIBBI_IPUCU,
            )
            metin = (sonuc.text or "").strip()
            temiz = metin.lower().strip()
            if not metin or temiz in SESSIZLIK_KALIBI or temiz.startswith("altyazı"):
                return ""
            return metin
        except Exception as hata:
            if model_adi == YEDEK_SES_MODELI:
                raise RuntimeError(f"Ses metne çevrilemedi: {hata}") from hata

    return ""
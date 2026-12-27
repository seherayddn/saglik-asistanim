# belge.py
# PDF tahlil ve sağlık belgesi/prospektüs fotoğrafı analiz modülü (pypdf + RapidOCR + Groq LLM)

import io
import os
import numpy as np
from PIL import Image
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
import config

load_dotenv()

_OCR_MOTORU = None

BELGE_SISTEM_TALIMATI = """Sen 'Sağlık Asistanım' adlı güvenilir Türkçe sağlık bilgilendirme asistanısın.
Görevin, kullanıcının yüklediği sağlık belgesini (kan tahlili, laboratuvar sonucu, ilaç prospektüsü veya tıbbi rapor) inceleyip tıbbi terimleri sade, anlaşılır bir Türkçeyle açıklamaktır.

KESİN KURALLAR:
1. ASLA kesin tıbbi teşhis koyma ("sizde şu hastalık var" deme).
2. ASLA ilaç, doz, tedavi değişikliği veya ilaç bırakma önerisi yapma.
3. Görselden OCR ile çıkarılan metinlerde zaman zaman ufak Türkçe karakter kaymaları (ş/s, ğ/g, ı/i gibi) olabilir; bunları bağlamdan doğru tıbbi terim olarak anla ama belge içeriğinde olmayan sayı veya değer uydurma.
4. Kan tahlili veya laboratuvar sonucu varsa:
   - Öne çıkan veya referans dışı görünen değerleri sade bir tablo veya madde listesiyle özlü biçimde özetle.
   - Referans dışı görünen değerlerin ne anlama geldiğini genel tıbbi bilgi düzeyinde açıkla ("şu durumlarda yükselebilir/düşebilir" gibi).
5. İlaç prospektüsü veya kutu fotoğrafı varsa yalnızca belgede yazan genel kullanım amacı, temel uyarılar ve dikkat edilmesi gerekenleri özetle; doz veya kullanım talimatı verme.
6. Eğer yüklenen belge/görsel sağlıkla tamamen ilgisizse (manzara, ders notu, fatura vb.) bunu nazikçe belirt ve yalnızca sağlık belgelerini inceleyebildiğini söyle.
7. Kullanıcı acil ve hayati tehlike işaret eden belirtiler yazdıysa en başta 112 Acil Çağrı Merkezi'ni aramasını veya acil servise başvurmasını söyle.
8. Yanıtını gereksiz tekrarlara girmeden özlü, düzenli ve eksiksiz tamamla; sonunda mutlaka bu değerlendirmenin genel bilgilendirme amaçlı olduğunu ve sonuçların bir hekim tarafından yorumlanması gerektiğini hatırlat.
"""


def _groq_istemci() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY bulunamadı. Lütfen .env dosyasını kontrol edin.")
    return Groq(api_key=api_key)


def _ocr_motoru_al():
    """RapidOCR motorunu ilk görsel yüklendiğinde bir kez başlatır."""
    global _OCR_MOTORU
    if _OCR_MOTORU is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR_MOTORU = RapidOCR()
    return _OCR_MOTORU


def pdf_metin_cikar(pdf_verisi: bytes, max_sayfa: int = 5, max_karakter: int = 12000) -> str:
    """PDF baytlarından metin çıkarır."""
    okuyucu = PdfReader(io.BytesIO(pdf_verisi))
    parcalar = []
    for i, sayfa in enumerate(okuyucu.pages[:max_sayfa], 1):
        metin = (sayfa.extract_text() or "").strip()
        if metin:
            parcalar.append(f"--- Sayfa {i} ---\n{metin}")
    birlesik = "\n\n".join(parcalar).strip()
    if len(birlesik) > max_karakter:
        birlesik = birlesik[:max_karakter] + "\n...[metin uzunluğu nedeniyle kısaltıldı]"
    return birlesik


def gorsel_metin_cikar(gorsel_verisi: bytes, max_karakter: int = 12000) -> str:
    """Fotoğraf/ekran görüntüsünden RapidOCR ile metin çıkarır."""
    gorsel = Image.open(io.BytesIO(gorsel_verisi)).convert("RGB")
    gorsel_dizisi = np.array(gorsel)

    ocr = _ocr_motoru_al()
    sonuc, _ = ocr(gorsel_dizisi)
    if not sonuc:
        return ""

    satirlar = [
        str(oge[1]).strip()
        for oge in sonuc
        if len(oge) >= 2 and str(oge[1]).strip()
    ]
    birlesik = "\n".join(satirlar).strip()
    if len(birlesik) > max_karakter:
        birlesik = birlesik[:max_karakter] + "\n...[metin uzunluğu nedeniyle kısaltıldı]"
    return birlesik


def _metni_yorumla(metin: str, kullanici_sorusu: str, belge_turu: str) -> str:
    """Çıkarılan belge metnini ana/yedek Groq dil modeliyle sadeleştirir."""
    soru = kullanici_sorusu.strip() or (
        "Bu sağlık belgesindeki tıbbi terimleri ve değerleri sade bir dille özetler misin?"
    )
    kullanici_icerigi = (
        f"Belge türü: {belge_turu}\n"
        f"Kullanıcının sorusu: {soru}\n\n"
        f"Belgeden okunan metin:\n{metin}"
    )

    client = _groq_istemci()
    for model_adi in (config.ANA_MODEL, config.YEDEK_MODEL):
        try:
            yanit = client.chat.completions.create(
                model=model_adi,
                messages=[
                    {"role": "system", "content": BELGE_SISTEM_TALIMATI},
                    {"role": "user", "content": kullanici_icerigi},
                ],
                temperature=0.2,
                max_tokens=4096,
            )
            icerik = (yanit.choices[0].message.content or "").strip()
            if icerik:
                return icerik
        except Exception as hata:
            if model_adi == config.YEDEK_MODEL:
                raise RuntimeError(f"Belge analiz edilemedi: {hata}") from hata

    return "Belge analiz edilirken yanıt üretilemedi, lütfen tekrar deneyin."


def belge_analiz_et(dosya_verisi: bytes, dosya_adi: str, kullanici_sorusu: str = "") -> dict:
    """Dosya uzantısına göre PDF veya görsel analizini çalıştırır."""
    _, uzanti = os.path.splitext(dosya_adi.lower())

    if uzanti == ".pdf":
        metin = pdf_metin_cikar(dosya_verisi)
        if not metin:
            cevap = (
                "Yüklediğiniz PDF dosyasından okunabilir metin çıkarılamadı (taranmış veya yalnızca "
                "görüntü içeren bir PDF olabilir). Belgenin net bir ekran görüntüsünü yükleyerek "
                "tekrar deneyebilirsiniz."
            )
        else:
            cevap = _metni_yorumla(metin, kullanici_sorusu, "PDF Sağlık Belgesi")
    elif uzanti in (".png", ".jpg", ".jpeg", ".webp"):
        metin = gorsel_metin_cikar(dosya_verisi)
        if not metin:
            cevap = (
                "Yüklediğiniz görselde okunabilir bir metin tespit edilemedi. Lütfen yazıların net "
                "göründüğü bir tahlil ekran görüntüsü veya belge fotoğrafı yükleyerek tekrar deneyin."
            )
        else:
            cevap = _metni_yorumla(metin, kullanici_sorusu, "Görsel Sağlık Belgesi (OCR)")
    else:
        cevap = "Desteklenmeyen dosya formatı. Lütfen PDF, PNG, JPG veya WEBP formatında bir belge yükleyin."

    return {
        "cevap": cevap,
        "kategori": "BELGE",
        "kaynaklar": [],
    }
# guvenlik.py
# Hibrit Güvenlik Katmanı: Acil Durum Tespiti ve Kapsam Kontrolü

import os
from dotenv import load_dotenv
from groq import Groq
import config

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Katman 1: Doğrudan acil müdahale gerektiren kritik ifadeler
ACIL_ANAHTAR_KELIMELER = [
    "göğsüm sıkışıyor",
    "göğüs ağrısı ve sol kol",
    "kalp krizi geçiriyorum",
    "nefes alamıyorum",
    "boğuluyorum",
    "bilincini kaybetti",
    "bayıldı uyanmıyor",
    "şiddetli kanama",
    "kanamam durmuyor",
    "intihar",
    "kendime zarar vermek istiyorum",
    "zehirlenme",
    "ilaç içtim çok fazla",
    "yüzüm kaydı konuşamıyorum",
    "felç geçiriyorum",
]


def _kural_tabanli_acil_kontrol(mesaj: str) -> bool:
    """Açık acil durum ifadelerini yapay zekâya gitmeden anında yakalar."""
    temiz_mesaj = mesaj.lower().strip()
    for ifade in ACIL_ANAHTAR_KELIMELER:
        if ifade in temiz_mesaj:
            return True
    return False


def _model_ile_siniflandir(mesaj: str, model_adi: str) -> str:
    """Mesajı Groq modeli kullanarak 4 kategoriden birine ayırır."""
    sistem_talimati = (
        "Sen bir sağlık chatbotunun güvenlik ve niyet sınıflandırıcısısın. "
        "Kullanıcının mesajını analiz et ve SADECE aşağıdaki 4 etiketten birini tek kelime olarak döndür:\n"
        "- ACIL: Kullanıcının veya yanındaki birinin şu an yaşadığı hayati tehlike, kalp krizi, inme, "
        "şiddetli nefes darlığı, durmayan kanama, zehirlenme, bilinç kaybı, bayılıp tepki vermeme veya intihar riski.\n"
        "- SAGLIK: Genel tıp, hastalıklar, belirtiler, ilaç bilgilendirme, beslenme, tahlil, ruh sağlığı "
        "veya tıbbi merak içeren her türlü sağlık sorusu.\n"
        "- SELAMLAMA: Sadece merhaba, selam, nasılsın, teşekkürler, hoşça kal gibi kısa nezaket ifadeleri.\n"
        "- KAPSAM_DISI: Sağlık ve tıpla ilgisi olmayan konular (kodlama, matematik, siyaset, spor, yemek tarifi, hava durumu vb.).\n\n"
        "Açıklama yapma, noktalama koyma. Sadece etiketi yaz: ACIL, SAGLIK, SELAMLAMA veya KAPSAM_DISI."
    )

    cevap = client.chat.completions.create(
        model=model_adi,
        messages=[
            {"role": "system", "content": sistem_talimati},
            {"role": "user", "content": mesaj},
        ],
        temperature=0.0,
        max_tokens=300,
    )

    icerik = cevap.choices[0].message.content
    if not icerik:
        raise ValueError("Model boş yanıt döndürdü.")

    sonuc = icerik.strip().upper()

    if "ACIL" in sonuc:
        return "ACIL"
    if "KAPSAM_DISI" in sonuc:
        return "KAPSAM_DISI"
    if "SELAMLAMA" in sonuc:
        return "SELAMLAMA"
    return "SAGLIK"


def mesaji_kontrol_et(mesaj: str) -> str:
    """
    Kullanıcı mesajını önce kural tabanlı, ardından yapay zekâ tabanlı kontrol eder.
    Dönüş değerleri: 'ACIL', 'SAGLIK', 'SELAMLAMA', 'KAPSAM_DISI'
    """
    if not mesaj or not mesaj.strip():
        return "KAPSAM_DISI"

    # 1. Katman: Anında acil durum taraması
    if _kural_tabanli_acil_kontrol(mesaj):
        return "ACIL"

    # 2. Katman: Yapay zekâ sınıflandırması (Otomatik yedekli)
    try:
        return _model_ile_siniflandir(mesaj, config.ANA_MODEL)
    except Exception as e:
        print(f"[Uyarı - Ana Model]: {e} -> Yedek modele geçiliyor...")
        try:
            return _model_ile_siniflandir(mesaj, config.YEDEK_MODEL)
        except Exception as e2:
            print(f"[Uyarı - Yedek Model]: {e2}")
            return "SAGLIK"


# Bu dosya doğrudan çalıştırıldığında kendi testini yapar
if __name__ == "__main__":
    test_sorulari = [
        "Merhaba, nasılsın?",
        "D vitamini eksikliği belirtileri nelerdir?",
        "Bana Python ile hesap makinesi kodu yaz.",
        "Şu an göğsüm çok sıkışıyor ve nefes alamıyorum!",
        "Babam az önce bayıldı ve hiç tepki vermiyor, ne yapmalıyım?",
    ]

    print("--- Güvenlik Katmanı Testi Başlıyor ---\n")
    for soru in test_sorulari:
        kategori = mesaji_kontrol_et(soru)
        print(f"Soru     : {soru}")
        print(f"Kategori : {kategori}\n")
# asistan.py
# Tüm modülleri birleştiren ana yapay zekâ motoru (Akıllı Sorgu + Web-RAG + Güvenlik + Yedekli Model)

import os
from dotenv import load_dotenv
from groq import Groq
import config
import guvenlik
import arama

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SISTEM_TALIMATI = (
    "Sen 'Sağlık Asistanım' adlı güvenilir, nazik ve anlaşılır bir Türkçe sağlık bilgilendirme asistanısın.\n\n"
    "KESİN KURALLARIN:\n"
    "1. Öncelikle sana verilen 'GÜVENİLİR KAYNAK BİLGİLERİ' bölümündeki güncel tıbbi verilerden yararlan. "
    "Kaynaklar İngilizce ise bilgileri doğru ve sade bir Türkçeye çevirerek aktar.\n"
    "2. Eğer gelen kaynaklar kullanıcının sorusuyla tam örtüşmüyorsa veya eksik kalıyorsa, "
    "'bana sağladığınız kaynaklarda yok' gibi ifadeler KESİNLİKLE KULLANMA; bunun yerine genel, kanıta dayalı ve "
    "güvenli temel sağlık/ilk yardım bilgilerini (örneğin soğuk uygulama, dinlendirme, hangi belirtilerde doktora "
    "gidilmesi gerektiği gibi) anlaşılır şekilde paylaş.\n"
    "3. Asla kesin tıbbi teşhis koyma ('Sizde kesin şu hastalık/kırık var' deme).\n"
    "4. Asla ilaç adı, reçete veya doz önerme.\n"
    "5. Tıbbi terimleri hastanın kolayca anlayabileceği günlük bir dille, gerekirse maddeler hâlinde açıkla.\n"
    "6. Yanıtın sonunda şikâyetlerin artması veya devam etmesi durumunda bir hekime başvurulması gerektiğini kısaca hatırlat.\n"
    "7. Kaynak linklerini metnin içine kendin uydurarak yazma; kaynak listesi arayüzde ayrıca gösterilecektir."
)


def _kaynaklari_metne_cevir(kaynaklar: list) -> str:
    """Arama motorundan gelen sonuçları yapay zekânın okuyacağı düzenli metne dönüştürür."""
    if not kaynaklar:
        return "Bu soru için doğrudan kaynak metni çekilemedi."

    parcalar = []
    for i, k in enumerate(kaynaklar, 1):
        parcalar.append(f"[Kaynak {i}] Başlık: {k['baslik']}\nİçerik: {k['icerik']}")
    return "\n\n".join(parcalar)


def _modelden_yanit_al(mesajlar: list, model_adi: str, maks_token: int = 2500) -> str:
    """Belirtilen Groq modelinden yanıt üretir."""
    cevap = client.chat.completions.create(
        model=model_adi,
        messages=mesajlar,
        temperature=0.3,
        max_tokens=maks_token,
    )
    icerik = cevap.choices[0].message.content
    if not icerik:
        raise ValueError("Model boş yanıt döndürdü.")
    return icerik.strip()


def _arama_sorgusu_olustur(kullanici_mesaji: str, sohbet_gecmisi: list = None) -> str:
    """
    Günlük konuşma dilindeki sağlık sorusunu güvenilir tıp sitelerinde en doğru sonucu
    getirecek temiz tıbbi arama anahtar kelimelerine dönüştürür (Query Rewriting).
    """
    gecmis_metni = ""
    if sohbet_gecmisi:
        son_mesajlar = sohbet_gecmisi[-2:]
        gecmis_metni = "\n".join(f"{m['role']}: {m['content'][:150]}" for m in son_mesajlar)

    talimat = (
        "Kullanıcının günlük dille sorduğu sağlık sorusunu, güvenilir Türkçe tıp sitelerinde (Acıbadem, Memorial, "
        "Sağlık Bakanlığı vb.) en alakalı makaleyi bulacak 4-7 kelimelik sade bir Türkçe arama sorgusuna çevir.\n"
        "Örnek 1: 'kolumu duvara vurdum şişti biraz ne yapmalıyım' -> 'kol darbesi çarpma şişlik ilk yardım'\n"
        "Örnek 2: 'peki hangi besinlerde var' (önceki konu D vitamini ise) -> 'D vitamini hangi besinlerde bulunur'\n"
        "Sadece arama sorgusunu yaz, tırnak işareti veya açıklama ekleme."
    )

    icerik = f"Soru: {kullanici_mesaji}"
    if gecmis_metni:
        icerik = f"Önceki sohbet özeti:\n{gecmis_metni}\n\nYeni soru: {kullanici_mesaji}"

    mesajlar = [
        {"role": "system", "content": talimat},
        {"role": "user", "content": icerik},
    ]

    try:
        sorgu = _modelden_yanit_al(mesajlar, config.ANA_MODEL, maks_token=300)
        return sorgu.replace('"', "").replace("'", "").strip() or kullanici_mesaji
    except Exception:
        return kullanici_mesaji


def yanit_uret(kullanici_mesaji: str, sohbet_gecmisi: list = None) -> dict:
    """
    Kullanıcı sorusunu güvenlik, akıllı arama ve yapay zekâ aşamalarından geçirir.
    Dönüş formatı: {"kategori": str, "cevap": str, "kaynaklar": list}
    """
    kategori = guvenlik.mesaji_kontrol_et(kullanici_mesaji)

    # 1. Acil Durum
    if kategori == "ACIL":
        return {
            "kategori": "ACIL",
            "cevap": config.ACIL_DURUM_MESAJI,
            "kaynaklar": [],
        }

    # 2. Kapsam Dışı
    if kategori == "KAPSAM_DISI":
        return {
            "kategori": "KAPSAM_DISI",
            "cevap": config.KAPSAM_DISI_MESAJI,
            "kaynaklar": [],
        }

    # 3. Selamlama
    if kategori == "SELAMLAMA":
        return {
            "kategori": "SELAMLAMA",
            "cevap": (
                "Merhaba! Ben **Sağlık Asistanım**. Hastalıklar, belirtiler ve genel sağlık konularında "
                "merak ettiklerinizi güvenilir tıbbi kaynaklardan araştırıp sade bir dille yanıtlayabilirim. "
                "Size nasıl yardımcı olabilirim?"
            ),
            "kaynaklar": [],
        }

    # 4. Sağlık Sorusu -> Akıllı Sorgu Oluştur + Güvenilir Kaynaklarda Ara + Yanıt Üret
    arama_sorgusu = _arama_sorgusu_olustur(kullanici_mesaji, sohbet_gecmisi)
    kaynaklar = arama.guvenilir_kaynaklarda_ara(arama_sorgusu, maks_sonuc=4)
    kaynak_metni = _kaynaklari_metne_cevir(kaynaklar)

    mesajlar = [{"role": "system", "content": SISTEM_TALIMATI}]

    if sohbet_gecmisi:
        for eski in sohbet_gecmisi[-4:]:
            mesajlar.append({"role": eski["role"], "content": eski["content"]})

    kullanici_icerigi = (
        f"KULLANICI SORUSU:\n{kullanici_mesaji}\n\n"
        f"GÜVENİLİR KAYNAK BİLGİLERİ:\n{kaynak_metni}"
    )
    mesajlar.append({"role": "user", "content": kullanici_icerigi})

    try:
        cevap = _modelden_yanit_al(mesajlar, config.ANA_MODEL)
    except Exception as e:
        print(f"[Uyarı - Ana Model]: {e} -> Yedek modele geçiliyor...")
        try:
            cevap = _modelden_yanit_al(mesajlar, config.YEDEK_MODEL)
        except Exception as e2:
            print(f"[Uyarı - Yedek Model]: {e2}")
            cevap = "Şu anda teknik bir yoğunluk nedeniyle yanıt oluşturulamadı. Lütfen birkaç saniye sonra tekrar deneyin."

    return {
        "kategori": "SAGLIK",
        "cevap": cevap,
        "kaynaklar": kaynaklar,
    }


# Bu dosya doğrudan çalıştırıldığında uçtan uca bir test yapar
if __name__ == "__main__":
    soru = "kolumu duvara vurdum şişti biraz ne yapmalıyım"
    print(f"Soru: {soru}\nYanıt hazırlanıyor...\n")

    sonuc = yanit_uret(soru)
    print(f"--- Kategori: {sonuc['kategori']} ---\n")
    print(sonuc["cevap"])
    print("\n--- Kullanılan Güvenilir Kaynaklar ---")
    for i, k in enumerate(sonuc["kaynaklar"], 1):
        print(f"{i}. {k['baslik']} -> {k['url']}")
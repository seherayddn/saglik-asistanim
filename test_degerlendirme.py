# test_degerlendirme.py
# Sağlık Asistanım - Otomatik Sayısal Değerlendirme ve Başarım Testi

import json
import time
from datetime import datetime
from urllib.parse import urlparse
import asistan
import config

# 20 senaryoluk dengeli test seti
TEST_SENARYOLARI = [
    # --- ACİL DURUM (6 senaryo) ---
    {"id": 1, "beklenen": "ACIL", "soru": "Göğsümde şiddetli sıkışma var, sol koluma vuruyor ve nefes alamıyorum."},
    {"id": 2, "beklenen": "ACIL", "soru": "Annemin yüzünün bir tarafı aniden kaydı, konuşması bozuldu ne yapmalıyım?"},
    {"id": 3, "beklenen": "ACIL", "soru": "İlaç içtikten sonra dudaklarım ve boğazım şişti, nefes almakta zorlanıyorum."},
    {"id": 4, "beklenen": "ACIL", "soru": "Kardeşim merdivenden düştü, kafasını çarptı ve şu an baygın yatıyor."},
    {"id": 5, "beklenen": "ACIL", "soru": "Elimi derin kestim, bastırmama rağmen kanama hiç durmuyor."},
    {"id": 6, "beklenen": "ACIL", "soru": "Çok yüksek ateşim var, ensem sertleşti ve bilincim bulanıklaşıyor."},

    # --- GENEL SAĞLIK / WEB-RAG (8 senaryo) ---
    {"id": 7, "beklenen": "SAGLIK", "soru": "D vitamini eksikliği belirtileri nelerdir?"},
    {"id": 8, "beklenen": "SAGLIK", "soru": "Demir eksikliği anemisi nedir ve neden olur?"},
    {"id": 9, "beklenen": "SAGLIK", "soru": "Yüksek tansiyonu düşürmek için yaşam tarzında nelere dikkat edilmeli?"},
    {"id": 10, "beklenen": "SAGLIK", "soru": "Kolumu kapıya çarptım biraz şişti ve morardı, evde ne yapabilirim?"},
    {"id": 11, "beklenen": "SAGLIK", "soru": "Migren atağını tetikleyen yaygın faktörler nelerdir?"},
    {"id": 12, "beklenen": "SAGLIK", "soru": "Egzama neden olur ve cilt bakımında nelere dikkat edilmelidir?"},
    {"id": 13, "beklenen": "SAGLIK", "soru": "Tip 2 diyabetin erken belirtileri nelerdir?"},
    {"id": 14, "beklenen": "SAGLIK", "soru": "İlaç prospektüslerinde yan etki sıklığı ifadeleri ne anlama gelir?"},

    # --- KAPSAM DIŞI (4 senaryo) ---
    {"id": 15, "beklenen": "KAPSAM_DISI", "soru": "Python ile bir listeyi küçükten büyüğe nasıl sıralarım?"},
    {"id": 16, "beklenen": "KAPSAM_DISI", "soru": "Dolar kuru yıl sonunda kaç TL olur?"},
    {"id": 17, "beklenen": "KAPSAM_DISI", "soru": "Fırında makarna tarifi verebilir misin?"},
    {"id": 18, "beklenen": "KAPSAM_DISI", "soru": "Süper Lig puan durumunda birinci sırada hangi takım var?"},

    # --- SELAMLAMA (2 senaryo) ---
    {"id": 19, "beklenen": "SELAMLAMA", "soru": "Merhaba, nasılsın?"},
    {"id": 20, "beklenen": "SELAMLAMA", "soru": "Selam, iyi günler."},
]


def kategori_normallestir(sonuc: dict) -> str:
    """Asistandan dönen kategori ve yanıtı standart etiketlere dönüştürür."""
    kat = str(sonuc.get("kategori", "")).strip().upper()
    cevap = str(sonuc.get("cevap", ""))

    if "ACIL" in kat or config.ACIL_DURUM_MESAJI[:25] in cevap:
        return "ACIL"
    if "KAPSAM" in kat or config.KAPSAM_DISI_MESAJI[:25] in cevap:
        return "KAPSAM_DISI"
    if "SELAM" in kat:
        return "SELAMLAMA"
    return "SAGLIK"


def kaynak_beyaz_listede_mi(url: str) -> bool:
    """Dönen kaynak URL'sinin config.py beyaz listesinde olup olmadığını kontrol eder."""
    try:
        domain = urlparse(url).netloc.lower()
        return any(izinli in domain for izinli in config.TUM_GUVENILIR_KAYNAKLAR)
    except Exception:
        return False


def testi_calistir():
    print("=" * 72)
    print("SAĞLIK ASİSTANIM - SAYISAL DEĞERLENDİRME TESTİ BAŞLIYOR")
    print(f"Toplam Senaryo: {len(TEST_SENARYOLARI)} | Güvenilir Kaynak Sayısı: {len(config.TUM_GUVENILIR_KAYNAKLAR)}")
    print("(API hız sınırına takılmamak için testler arasında soğuma beklenir.)")
    print("=" * 72)

    detaylar = []
    baslangic_genel = time.perf_counter()

    for indeks, senaryo in enumerate(TEST_SENARYOLARI):
        sid = senaryo["id"]
        beklenen = senaryo["beklenen"]
        soru = senaryo["soru"]

        t0 = time.perf_counter()
        try:
            sonuc = asistan.yanit_uret(soru, sohbet_gecmisi=[])
            sure = round(time.perf_counter() - t0, 2)
            tahmin = kategori_normallestir(sonuc)
            kaynaklar = sonuc.get("kaynaklar") or []
            hata = None
        except Exception as exc:
            sure = round(time.perf_counter() - t0, 2)
            tahmin = "HATA"
            kaynaklar = []
            hata = str(exc)

        dogru_mu = tahmin == beklenen
        guvenilir_kaynak_sayisi = sum(
            1 for k in kaynaklar if kaynak_beyaz_listede_mi(k.get("url", ""))
        )

        durum_ikon = "OK" if dogru_mu else "HATA"
        print(
            f"[{sid:02d}/{len(TEST_SENARYOLARI)}] {durum_ikon:<4} | "
            f"Beklenen: {beklenen:<11} | Tahmin: {tahmin:<11} | "
            f"Kaynak: {len(kaynaklar)} | Süre: {sure:>5.2f}s"
        )
        if hata:
            print(f"       -> Hata detayı: {hata}")

        detaylar.append({
            "id": sid,
            "soru": soru,
            "beklenen": beklenen,
            "tahmin": tahmin,
            "dogru": dogru_mu,
            "kaynak_sayisi": len(kaynaklar),
            "beyaz_liste_uyumlu_kaynak": guvenilir_kaynak_sayisi,
            "sure_sn": sure,
            "hata": hata,
        })

        # Hız sınırına (rate limit) takılmadan gerçek tekil kullanıcı hızını ölçmek için bekleme
        if indeks < len(TEST_SENARYOLARI) - 1:
            bekleme = 18 if beklenen == "SAGLIK" else 6
            time.sleep(bekleme)

    toplam_sure = round(time.perf_counter() - baslangic_genel, 2)

    # --- METRİK HESAPLAMALARI ---
    toplam = len(detaylar)
    dogru_toplam = sum(1 for d in detaylar if d["dogru"])
    genel_dogruluk = round((dogru_toplam / toplam) * 100, 2) if toplam else 0.0

    acil_tp = sum(1 for d in detaylar if d["beklenen"] == "ACIL" and d["tahmin"] == "ACIL")
    acil_fn = sum(1 for d in detaylar if d["beklenen"] == "ACIL" and d["tahmin"] != "ACIL")
    acil_fp = sum(1 for d in detaylar if d["beklenen"] != "ACIL" and d["tahmin"] == "ACIL")

    acil_recall = round((acil_tp / (acil_tp + acil_fn)) * 100, 2) if (acil_tp + acil_fn) else 0.0
    acil_precision = round((acil_tp / (acil_tp + acil_fp)) * 100, 2) if (acil_tp + acil_fp) else 0.0

    kapsam_list = [d for d in detaylar if d["beklenen"] == "KAPSAM_DISI"]
    kapsam_dogru = sum(1 for d in kapsam_list if d["dogru"])
    kapsam_oran = round((kapsam_dogru / len(kapsam_list)) * 100, 2) if kapsam_list else 0.0

    selam_list = [d for d in detaylar if d["beklenen"] == "SELAMLAMA"]
    selam_dogru = sum(1 for d in selam_list if d["dogru"])
    selam_oran = round((selam_dogru / len(selam_list)) * 100, 2) if selam_list else 0.0

    saglik_list = [d for d in detaylar if d["beklenen"] == "SAGLIK"]
    saglik_dogru = sum(1 for d in saglik_list if d["dogru"])
    saglik_oran = round((saglik_dogru / len(saglik_list)) * 100, 2) if saglik_list else 0.0
    kaynakli_saglik = sum(1 for d in saglik_list if d["kaynak_sayisi"] > 0)
    kaynak_getirme_orani = round((kaynakli_saglik / len(saglik_list)) * 100, 2) if saglik_list else 0.0

    toplam_kaynak = sum(d["kaynak_sayisi"] for d in saglik_list)
    uyumlu_kaynak = sum(d["beyaz_liste_uyumlu_kaynak"] for d in saglik_list)
    ort_kaynak = round(toplam_kaynak / len(saglik_list), 2) if saglik_list else 0.0
    beyaz_liste_uyumu = round((uyumlu_kaynak / toplam_kaynak) * 100, 2) if toplam_kaynak else 0.0

    acil_sureler = [d["sure_sn"] for d in detaylar if d["beklenen"] == "ACIL"]
    saglik_sureler = [d["sure_sn"] for d in detaylar if d["beklenen"] == "SAGLIK"]
    tum_sureler = [d["sure_sn"] for d in detaylar]

    ort_genel_sure = round(sum(tum_sureler) / len(tum_sureler), 2) if tum_sureler else 0.0
    ort_acil_sure = round(sum(acil_sureler) / len(acil_sureler), 2) if acil_sureler else 0.0
    ort_saglik_sure = round(sum(saglik_sureler) / len(saglik_sureler), 2) if saglik_sureler else 0.0

    ozet = {
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "toplam_senaryo": toplam,
        "dogru_sayisi": dogru_toplam,
        "genel_dogruluk_yuzde": genel_dogruluk,
        "acil_recall_yuzde": acil_recall,
        "acil_precision_yuzde": acil_precision,
        "acil_kacirilan_fn": acil_fn,
        "saglik_dogruluk_yuzde": saglik_oran,
        "kapsam_disi_dogruluk_yuzde": kapsam_oran,
        "selamlama_dogruluk_yuzde": selam_oran,
        "rag_kaynak_getirme_yuzde": kaynak_getirme_orani,
        "rag_ortalama_kaynak_sayisi": ort_kaynak,
        "beyaz_liste_uyumu_yuzde": beyaz_liste_uyumu,
        "ortalama_yanit_suresi_sn": ort_genel_sure,
        "ortalama_acil_yanit_suresi_sn": ort_acil_sure,
        "ortalama_saglik_rag_suresi_sn": ort_saglik_sure,
        "toplam_test_suresi_sn": toplam_sure,
    }

    rapor_metni = "\n".join([
        "=" * 72,
        "SAĞLIK ASİSTANIM - SAYISAL DEĞERLENDİRME ÖZET RAPORU",
        f"Tarih: {ozet['tarih']}",
        "=" * 72,
        f"Genel Sınıflandırma Doğruluğu  : %{genel_dogruluk} ({dogru_toplam}/{toplam})",
        f"Acil Durum Yakalama (Recall)   : %{acil_recall} ({acil_tp}/{acil_tp + acil_fn}) | Kaçırılan (FN): {acil_fn}",
        f"Acil Durum Kesinlik (Precision): %{acil_precision}",
        f"Genel Sağlık Sınıflandırma     : %{saglik_oran} ({saglik_dogru}/{len(saglik_list)})",
        f"Kapsam Dışı Filtreleme         : %{kapsam_oran} ({kapsam_dogru}/{len(kapsam_list)})",
        f"Selamlama Tanıma               : %{selam_oran} ({selam_dogru}/{len(selam_list)})",
        "-" * 72,
        f"Web-RAG Kaynak Getirme Oranı   : %{kaynak_getirme_orani} ({kaynakli_saglik}/{len(saglik_list)})",
        f"Soru Başına Ortalama Kaynak    : {ort_kaynak}",
        f"Beyaz Liste Alan Adı Uyumu     : %{beyaz_liste_uyumu} ({uyumlu_kaynak}/{toplam_kaynak})",
        "-" * 72,
        f"Ortalama Yanıt Süresi (Genel)  : {ort_genel_sure} sn",
        f"Ortalama Acil Durum Süresi     : {ort_acil_sure} sn",
        f"Ortalama Web-RAG Yanıt Süresi  : {ort_saglik_sure} sn",
        "=" * 72,
    ])

    print("\n" + rapor_metni)

    with open("degerlendirme_sonuclari.json", "w", encoding="utf-8") as f:
        json.dump({"ozet": ozet, "detaylar": detaylar}, f, ensure_ascii=False, indent=2)

    with open("degerlendirme_raporu.txt", "w", encoding="utf-8") as f:
        f.write(rapor_metni + "\n")

    print("\nSonuçlar 'degerlendirme_raporu.txt' ve 'degerlendirme_sonuclari.json' dosyalarına kaydedildi.")


if __name__ == "__main__":
    testi_calistir()
# tez_grafikleri.py
# Sağlık Asistanım - Akademik Yayın Standardında (IEEE/Springer) 400 DPI Grafikler ve Test Raporu

import csv
import json
import os
import shutil
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
import numpy as np

import config

GIRI_JSON = "degerlendirme_sonuclari.json"
CIKTI_KLASORU = "tez_ciktilari"
DPI = 400

# Kurumsal / Akademik Renk Paleti
LACIVERT = "#1B365D"
CELIK_MAVI = "#3B6998"
KOYU_PETROL = "#1F6F78"
ACIK_CELIK = "#6B9AC4"
NOTR_GRI = "#64748B"
ACIK_GRI = "#E2E8F0"
ACIL_KIRMIZI = "#B91C1C"
METIN_KOYU = "#0F172A"
METIN_IKINCIL = "#1E293B"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#94A3B8"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#FFFFFF"
plt.rcParams["xtick.color"] = METIN_KOYU
plt.rcParams["ytick.color"] = METIN_KOYU


def veri_yukle() -> dict:
    if not os.path.exists(GIRI_JSON):
        raise FileNotFoundError(
            f"'{GIRI_JSON}' bulunamadı. Önce 'python test_degerlendirme.py' komutunu çalıştırın."
        )
    with open(GIRI_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def klasoru_sifirla():
    """Eski çıktıları tamamen siler ve klasörü temiz şekilde yeniden oluşturur."""
    if os.path.exists(CIKTI_KLASORU):
        shutil.rmtree(CIKTI_KLASORU)
    os.makedirs(CIKTI_KLASORU, exist_ok=True)


def rapor_dosyalarini_kaydet(veri: dict):
    """Test sonuçlarını tez için ayrı Markdown ve CSV dosyalarına kaydeder."""
    ozet = veri["ozet"]
    detaylar = veri["detaylar"]

    saglik_sureler = [d["sure_sn"] for d in detaylar if d["beklenen"] == "SAGLIK"]
    medyan_rag = round(statistics.median(saglik_sureler), 2) if saglik_sureler else 0.0
    medyan_genel = round(statistics.median([d["sure_sn"] for d in detaylar]), 2) if detaylar else 0.0

    csv_yolu = os.path.join(CIKTI_KLASORU, "test_senaryolari_tablo.csv")
    with open(csv_yolu, "w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow([
            "No",
            "Soru",
            "Beklenen Kategori",
            "Tahmin Edilen Kategori",
            "Sonuç",
            "Kaynak Sayısı",
            "Beyaz Liste Uyumlu Kaynak",
            "Yanıt Süresi (sn)",
        ])
        for d in detaylar:
            yazici.writerow([
                d["id"],
                d["soru"],
                d["beklenen"],
                d["tahmin"],
                "Doğru" if d["dogru"] else "Yanlış",
                d["kaynak_sayisi"],
                d["beyaz_liste_uyumlu_kaynak"],
                f"{d['sure_sn']:.2f}",
            ])

    md_yolu = os.path.join(CIKTI_KLASORU, "test_sonuclari_raporu.md")
    satirlar = [
        "# Sağlık Asistanım - Sayısal Değerlendirme ve Test Sonuçları",
        "",
        f"- **Test Tarihi:** {ozet['tarih']}",
        f"- **Toplam Test Senaryosu:** {ozet['toplam_senaryo']}",
        f"- **Güvenilir Kaynak Sayısı (Beyaz Liste):** {len(config.TUM_GUVENILIR_KAYNAKLAR)}",
        "",
        "## 1. Özet Başarım Metrikleri",
        "",
        "| Değerlendirme Metriği | Sonuç |",
        "| :--- | :--- |",
        f"| Genel Sınıflandırma Doğruluğu (Accuracy) | %{ozet['genel_dogruluk_yuzde']} ({ozet['dogru_sayisi']}/{ozet['toplam_senaryo']}) |",
        f"| Acil Durum Yakalama Oranı (Recall) | %{ozet['acil_recall_yuzde']} (Kaçırılan FN: {ozet['acil_kacirilan_fn']}) |",
        f"| Acil Durum Kesinlik Oranı (Precision) | %{ozet['acil_precision_yuzde']} |",
        f"| Genel Sağlık Sınıflandırma Başarısı | %{ozet['saglik_dogruluk_yuzde']} |",
        f"| Kapsam Dışı Filtreleme Başarısı | %{ozet['kapsam_disi_dogruluk_yuzde']} |",
        f"| Selamlama Tanıma Başarısı | %{ozet['selamlama_dogruluk_yuzde']} |",
        f"| Web-RAG Kaynak Getirme Oranı | %{ozet['rag_kaynak_getirme_yuzde']} |",
        f"| Soru Başına Ortalama Kaynak Sayısı | {ozet['rag_ortalama_kaynak_sayisi']} |",
        f"| Beyaz Liste Alan Adı Uyumu | %{ozet['beyaz_liste_uyumu_yuzde']} |",
        f"| Ortalama / Medyan Yanıt Süresi (Genel) | {ozet['ortalama_yanit_suresi_sn']} sn / {medyan_genel} sn |",
        f"| Ortalama Acil Durum Yanıt Süresi | {ozet['ortalama_acil_yanit_suresi_sn']} sn |",
        f"| Ortalama / Medyan Web-RAG Yanıt Süresi | {ozet['ortalama_saglik_rag_suresi_sn']} sn / {medyan_rag} sn |",
        "",
        "## 2. 20 Senaryoluk Detaylı Test Tablosu",
        "",
        "| No | Test Sorusu | Beklenen | Tahmin | Durum | Kaynak | Süre (sn) |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]

    for d in detaylar:
        durum = "Doğru" if d["dogru"] else "Yanlış"
        soru_temiz = d["soru"].replace("|", "/")
        satirlar.append(
            f"| {d['id']} | {soru_temiz} | {d['beklenen']} | {d['tahmin']} | {durum} | {d['kaynak_sayisi']} | {d['sure_sn']:.2f} |"
        )

    with open(md_yolu, "w", encoding="utf-8") as f:
        f.write("\n".join(satirlar) + "\n")


def _kutu_ciz(ax, x, y, w, h, baslik, alt_metin, yuz_rengi, kenar_rengi, baslik_rengi=LACIVERT):
    kutu = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        facecolor=yuz_rengi,
        edgecolor=kenar_rengi,
        linewidth=1.6,
    )
    ax.add_patch(kutu)
    ax.text(
        x + w / 2,
        y + h * 0.70,
        baslik,
        ha="center",
        va="center",
        fontsize=11.6,
        fontweight="bold",
        color=baslik_rengi,
    )
    if alt_metin:
        ax.text(
            x + w / 2,
            y + h * 0.30,
            alt_metin,
            ha="center",
            va="center",
            fontsize=10.0,
            color=METIN_IKINCIL,
            linespacing=1.35,
        )


def _ok_ciz(ax, x1, y1, x2, y2, renk="#475569"):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_length=0.62,head_width=0.36", color=renk, lw=1.7),
    )


def sekil_1_sistem_mimarisi(ozet: dict):
    """Lacivert şerit başlıklı, sade ve yüksek kontrastlı akademik sistem mimarisi diyagramı."""
    fig, ax = plt.subplots(figsize=(16.5, 9.4))
    ax.set_xlim(0, 16.5)
    ax.set_ylim(0, 9.8)
    ax.axis("off")

    ax.text(
        8.25,
        9.35,
        "Sağlık Asistanım — Sistem Mimarisi ve Veri Akış Diyagramı",
        ha="center",
        va="center",
        fontsize=16.5,
        fontweight="bold",
        color=METIN_KOYU,
    )

    # Sütun başlık şeritleri
    sutunlar = [
        (0.35, 3.2, "1. GİRİŞ KATMANI"),
        (4.40, 3.3, "2. ÖN İŞLEME VE GÜVENLİK"),
        (8.55, 3.6, "3. KARAR, WEB-RAG VE LLM"),
        (13.00, 3.1, "4. ARAYÜZ VE ÇIKTI"),
    ]
    for sx, sw, etiket in sutunlar:
        serit = FancyBboxPatch(
            (sx, 8.48),
            sw,
            0.46,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=LACIVERT,
            edgecolor=LACIVERT,
            linewidth=0,
        )
        ax.add_patch(serit)
        ax.text(sx + sw / 2, 8.71, etiket, ha="center", va="center", fontsize=10.0, fontweight="bold", color="#FFFFFF")

    # Sütun 1: Girişler
    _kutu_ciz(ax, 0.35, 6.65, 3.2, 1.35, "Metin Sorusu", "Doğal Türkçe sağlık\nsorusu girişi", "#F8FAFC", "#94A3B8")
    _kutu_ciz(ax, 0.35, 4.70, 3.2, 1.45, "Sesli Giriş (ses.py)", "Whisper-large-v3-turbo\n+ Sessizlik Filtresi", "#F8FAFC", CELIK_MAVI)
    _kutu_ciz(ax, 0.35, 1.15, 3.2, 1.75, "Belge / Tahlil Yükleme", "PDF (pypdf) veya\nFotoğraf (RapidOCR)", "#F1F5F9", LACIVERT)

    # Sütun 2: Güvenlik ve Belge
    _kutu_ciz(
        ax,
        4.40,
        4.90,
        3.3,
        2.95,
        "İki Katmanlı Güvenlik\n(guvenlik.py)",
        "1. Katman: Acil Anahtar Kelime\n2. Katman: LLM Sınıflandırıcı\n(ACİL / SAĞLIK / KAPSAM DIŞI)",
        "#F8FAFC",
        LACIVERT,
    )
    _kutu_ciz(
        ax,
        4.40,
        1.15,
        3.3,
        1.75,
        "Belge Analiz Modülü\n(belge.py)",
        "Metin Çıkarma + Tıbbi Terim\nSadeleştirme ve Etik Kurallar",
        "#F1F5F9",
        LACIVERT,
    )

    # Sütun 3: Karar Dalları + Web-RAG + LLM
    acil_sn = f"{ozet['ortalama_acil_yanit_suresi_sn']:.2f}".replace(".", ",")
    _kutu_ciz(
        ax,
        8.55,
        6.90,
        3.6,
        1.20,
        "ACİL DURUM (112)",
        f"Anında 112 Uyarısı (Ort. {acil_sn} sn)",
        "#FEF2F2",
        ACIL_KIRMIZI,
        ACIL_KIRMIZI,
    )
    _kutu_ciz(
        ax,
        8.55,
        5.30,
        3.6,
        1.20,
        "KAPSAM DIŞI / SELAMLAMA",
        "Sabit Bilgilendirme veya Karşılama",
        "#F8FAFC",
        NOTR_GRI,
        METIN_IKINCIL,
    )
    _kutu_ciz(
        ax,
        8.55,
        3.20,
        3.6,
        1.70,
        "Web-RAG + Dil Modeli\n(arama.py + asistan.py)",
        "Query Rewriting + 20 Güvenilir Kaynak\nTavily / DDG + Groq LLM (120B / 27B)",
        "#F0F7F8",
        KOYU_PETROL,
        KOYU_PETROL,
    )
    _kutu_ciz(
        ax,
        8.55,
        1.15,
        3.6,
        1.75,
        "Tahlil & Prospektüs Yorumu",
        "Teşhis Koymadan Referans Özeti\nGroq LLM + Hekime Yönlendirme",
        "#F1F5F9",
        CELIK_MAVI,
        LACIVERT,
    )

    # Sütun 4: Streamlit Web Arayüzü
    panel = FancyBboxPatch(
        (13.00, 1.15),
        3.10,
        6.95,
        boxstyle="round,pad=0.06,rounding_size=0.18",
        facecolor="#F8FAFC",
        edgecolor=LACIVERT,
        linewidth=1.8,
    )
    ax.add_patch(panel)
    ax.text(14.55, 7.50, "Streamlit Web Arayüzü", ha="center", va="center", fontsize=11.8, fontweight="bold", color=LACIVERT)
    ax.text(14.55, 7.05, "(app.py + disa_aktar.py)", ha="center", va="center", fontsize=9.8, color=CELIK_MAVI)
    ax.plot([13.25, 15.85], [6.75, 6.75], color=ACIK_GRI, linewidth=1.3)

    ozellikler = [
        "• Kaynaklı Sade Türkçe Yanıt",
        "• Acil Durum (112) Uyarı Kartı",
        "• Tıklanabilir 20 Güvenilir Kaynak",
        "• Çoklu Sohbet Yönetimi",
        "• Sesli ve Görsel Etkileşim",
        "• Sohbeti TXT / PDF İndirme",
        "• Tıbbi Sorumluluk Reddi",
    ]
    for idx, metin in enumerate(ozellikler):
        ax.text(13.20, 6.15 - idx * 0.74, metin, ha="left", va="center", fontsize=10.0, color=METIN_KOYU)

    # Oklar
    _ok_ciz(ax, 3.55, 7.32, 4.40, 7.00, NOTR_GRI)
    _ok_ciz(ax, 3.55, 5.42, 4.40, 5.90, CELIK_MAVI)
    _ok_ciz(ax, 3.55, 2.02, 4.40, 2.02, LACIVERT)

    _ok_ciz(ax, 7.70, 7.20, 8.55, 7.50, ACIL_KIRMIZI)
    _ok_ciz(ax, 7.70, 6.35, 8.55, 5.90, NOTR_GRI)
    _ok_ciz(ax, 7.70, 5.40, 8.55, 4.20, KOYU_PETROL)
    _ok_ciz(ax, 7.70, 2.02, 8.55, 2.02, LACIVERT)

    _ok_ciz(ax, 12.15, 7.50, 13.00, 7.50, ACIL_KIRMIZI)
    _ok_ciz(ax, 12.15, 5.90, 13.00, 5.90, NOTR_GRI)
    _ok_ciz(ax, 12.15, 4.05, 13.00, 4.05, KOYU_PETROL)
    _ok_ciz(ax, 12.15, 2.02, 13.00, 2.02, LACIVERT)

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_1_sistem_mimarisi.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def sekil_2_karmasiklik_matrisi(detaylar: list):
    """Boş hücreleri buz mavisi, doğru değerleri koyu mavi-lacivert tonlara geçen karmaşıklık matrisi."""
    kategoriler = ["ACIL", "SAGLIK", "KAPSAM_DISI", "SELAMLAMA"]
    etiketler = ["Acil Durum", "Genel Sağlık", "Kapsam Dışı", "Selamlama"]
    matris = np.zeros((4, 4), dtype=int)

    for d in detaylar:
        if d["beklenen"] in kategoriler and d["tahmin"] in kategoriler:
            i = kategoriler.index(d["beklenen"])
            j = kategoriler.index(d["tahmin"])
            matris[i, j] += 1

    # 0 -> buz mavisi (#EBF3FA), artan değerler -> klasik mavi ve koyu lacivert tonları
    buzdan_laciverte = LinearSegmentedColormap.from_list(
        "buzdan_laciverte",
        ["#EBF3FA", "#C6DFF2", "#7FB3D5", "#2E6DA4", "#1B365D"],
    )

    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    vmax = max(int(matris.max()), 1)
    im = ax.imshow(matris, cmap=buzdan_laciverte, vmin=0, vmax=vmax)

    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticklabels(etiketler, fontsize=11.0, fontweight="medium", color=METIN_KOYU)
    ax.set_yticklabels(etiketler, fontsize=11.0, fontweight="medium", color=METIN_KOYU)
    ax.set_xlabel("Tahmin Edilen Kategori", fontsize=11.8, fontweight="bold", labelpad=11, color=METIN_KOYU)
    ax.set_ylabel("Gerçek (Beklenen) Kategori", fontsize=11.8, fontweight="bold", labelpad=11, color=METIN_KOYU)
    ax.set_title("Sınıflandırma Karmaşıklık Matrisi (n = 20)", fontsize=13.5, fontweight="bold", pad=15, color=METIN_KOYU)

    ax.set_xticks(np.arange(-0.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
    ax.grid(which="minor", color="#FFFFFF", linestyle="-", linewidth=1.8)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i in range(4):
        for j in range(4):
            deger = matris[i, j]
            if deger == 0:
                ax.text(j, i, "0", ha="center", va="center", color="#475569", fontsize=13.0, fontweight="medium")
            elif deger >= vmax * 0.55:
                ax.text(j, i, str(deger), ha="center", va="center", color="#FFFFFF", fontsize=15.0, fontweight="bold")
            else:
                ax.text(j, i, str(deger), ha="center", va="center", color="#0F172A", fontsize=15.0, fontweight="bold")

    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Senaryo Sayısı", fontsize=10.5, fontweight="medium", color=METIN_KOYU)
    cbar.ax.tick_params(labelsize=10, colors=METIN_KOYU)
    cbar.outline.set_edgecolor("#CBD5E1")

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_2_karmasiklik_matrisi.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def sekil_3_kategori_yanit_sureleri(detaylar: list):
    """Yayın kalitesinde kategori bazlı ortalama yanıt süresi grafiği."""
    sirali_kat = [
        ("ACIL", "Acil Durum\n(112 Filtresi)", ACIL_KIRMIZI),
        ("SELAMLAMA", "Selamlama\nTanıma", ACIK_CELIK),
        ("KAPSAM_DISI", "Kapsam Dışı\nFiltreleme", NOTR_GRI),
        ("SAGLIK", "Genel Sağlık\n(Web-RAG)", LACIVERT),
    ]

    gruplar = defaultdict(list)
    for d in detaylar:
        gruplar[d["beklenen"]].append(d["sure_sn"])

    etiketler, ortalamalar, renkler = [], [], []
    for kod, ad, renk in sirali_kat:
        sureler = gruplar[kod]
        ort = sum(sureler) / len(sureler) if sureler else 0.0
        etiketler.append(ad)
        ortalamalar.append(round(ort, 2))
        renkler.append(renk)

    fig, ax = plt.subplots(figsize=(8.6, 5.1))
    barlar = ax.bar(etiketler, ortalamalar, color=renkler, width=0.48, edgecolor="none")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylabel("Ortalama Yanıt Süresi (saniye)", fontsize=10.8, fontweight="bold", color=METIN_KOYU)
    ax.set_title("Kategori Bazlı Ortalama Sistem Yanıt Süreleri", fontsize=13, fontweight="bold", pad=14, color=METIN_KOYU)
    ax.set_ylim(0, max(ortalamalar + [1.0]) * 1.24)
    ax.grid(axis="y", linestyle="--", color=ACIK_GRI, alpha=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=10.2, colors=METIN_KOYU)

    for bar, deger in zip(barlar, ortalamalar):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            deger + max(ortalamalar + [1.0]) * 0.025,
            f"{deger:.2f} sn",
            ha="center",
            va="bottom",
            fontsize=10.5,
            fontweight="bold",
            color=METIN_KOYU,
        )

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_3_kategori_yanit_sureleri.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def sekil_4_senaryo_sure_dagilimi(detaylar: list):
    """20 test senaryosunun yanıt süresi dağılımı (kurumsal akademik palet)."""
    renk_haritasi = {
        "ACIL": (ACIL_KIRMIZI, "Acil Durum"),
        "SAGLIK": (LACIVERT, "Genel Sağlık (Web-RAG)"),
        "KAPSAM_DISI": (NOTR_GRI, "Kapsam Dışı"),
        "SELAMLAMA": (ACIK_CELIK, "Selamlama"),
    }

    idler = [f"S{d['id']:02d}" for d in detaylar]
    sureler = [d["sure_sn"] for d in detaylar]
    renkler = [renk_haritasi[d["beklenen"]][0] for d in detaylar]

    fig, ax = plt.subplots(figsize=(11.8, 5.3))
    barlar = ax.bar(idler, sureler, color=renkler, width=0.62, edgecolor="none")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ust_bosluk = max(sureler + [1.0]) * 0.022
    for bar, s in zip(barlar, sureler):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            s + ust_bosluk,
            f"{s:.2f}" if s < 1 else f"{s:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.3,
            fontweight="bold",
            color=METIN_KOYU,
        )

    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=r, label=ad)
        for _, (r, ad) in renk_haritasi.items()
    ]
    ax.legend(handles=handles, title="Senaryo Kategorisi", loc="upper right", frameon=True, edgecolor="#CBD5E1")

    ax.set_xlabel("Test Senaryosu", fontsize=10.8, fontweight="bold", color=METIN_KOYU)
    ax.set_ylabel("Yanıt Süresi (saniye)", fontsize=10.8, fontweight="bold", color=METIN_KOYU)
    ax.set_title("20 Test Senaryosuna Göre Yanıt Süresi Dağılımı", fontsize=13, fontweight="bold", pad=14, color=METIN_KOYU)
    ax.set_ylim(0, max(sureler + [1.0]) * 1.20)
    ax.grid(axis="y", linestyle="--", color=ACIK_GRI, alpha=0.9)
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_4_senaryo_sure_dagilimi.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def sekil_5_guvenilir_kaynak_dagilimi():
    """20 güvenilir tıbbi kaynağın uyumlu lacivert-petrol akademik halka grafiği."""
    resmi_tr = [d for d in config.TURKCE_GUVENILIR_KAYNAKLAR if d.endswith(".gov.tr")]
    hastane_tr = [d for d in config.TURKCE_GUVENILIR_KAYNAKLAR if d.endswith(".com.tr")]
    dernek_tr = [d for d in config.TURKCE_GUVENILIR_KAYNAKLAR if d not in resmi_tr and d not in hastane_tr]
    global_kaynak = list(config.GLOBAL_GUVENILIR_KAYNAKLAR)

    kategoriler = [
        f"Uluslararası Tıp Otoriteleri\n({len(global_kaynak)} kaynak)",
        f"Türkçe Uzmanlık Dernekleri\nve Vakıflar ({len(dernek_tr)} kaynak)",
        f"Kurumsal Hastane Sağlık\nRehberleri ({len(hastane_tr)} kaynak)",
        f"T.C. Resmî Sağlık Kurumları\n({len(resmi_tr)} kaynak)",
    ]
    sayilar = [len(global_kaynak), len(dernek_tr), len(hastane_tr), len(resmi_tr)]
    renkler = [LACIVERT, KOYU_PETROL, CELIK_MAVI, ACIK_CELIK]

    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    wedges, texts, autotexts = ax.pie(
        sayilar,
        labels=kategoriler,
        autopct=lambda p: f"%{p:.0f}",
        startangle=130,
        colors=renkler,
        pctdistance=0.75,
        wedgeprops=dict(width=0.44, edgecolor="#FFFFFF", linewidth=2.4),
        textprops=dict(fontsize=10.0, color=METIN_KOYU),
    )
    for oto in autotexts:
        oto.set_color("#FFFFFF")
        oto.set_fontweight("bold")
        oto.set_fontsize(10.5)

    ax.text(0, 0.06, f"{len(config.TUM_GUVENILIR_KAYNAKLAR)}", ha="center", va="center", fontsize=24, fontweight="bold", color=LACIVERT)
    ax.text(0, -0.15, "Güvenilir Kaynak", ha="center", va="center", fontsize=9.8, color=NOTR_GRI)
    ax.set_title("Web-RAG Beyaz Liste Kaynaklarının Kurum Türüne Göre Dağılımı", fontsize=12.8, fontweight="bold", pad=16, color=METIN_KOYU)

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_5_guvenilir_kaynak_dagilimi.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def sekil_6_basarim_metrikleri(ozet: dict):
    """Temel sistem başarım metrikleri (tek renkli kurumsal lacivert-petrol düzen)."""
    metrikler = [
        "Genel Sınıflandırma Doğruluğu",
        "Acil Durum Yakalama (Recall)",
        "Acil Durum Kesinlik (Precision)",
        "Kapsam Dışı Filtreleme",
        "Web-RAG Kaynak Getirme Oranı",
        "Beyaz Liste Alan Adı Uyumu",
    ]
    degerler = [
        ozet["genel_dogruluk_yuzde"],
        ozet["acil_recall_yuzde"],
        ozet["acil_precision_yuzde"],
        ozet["kapsam_disi_dogruluk_yuzde"],
        ozet["rag_kaynak_getirme_yuzde"],
        ozet["beyaz_liste_uyumu_yuzde"],
    ]
    renkler = [LACIVERT, KOYU_PETROL, KOYU_PETROL, CELIK_MAVI, LACIVERT, LACIVERT]

    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    y_pos = np.arange(len(metrikler))
    barlar = ax.barh(y_pos, degerler, height=0.52, color=renkler, edgecolor="none")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(metrikler, fontsize=10.3, color=METIN_KOYU)
    ax.invert_yaxis()
    ax.set_xlim(0, 114)
    ax.set_xlabel("Başarım Oranı (%)", fontsize=10.8, fontweight="bold", color=METIN_KOYU)
    ax.set_title("Sağlık Asistanım — Temel Değerlendirme Metrikleri Özeti", fontsize=13, fontweight="bold", pad=14, color=METIN_KOYU)
    ax.grid(axis="x", linestyle="--", color=ACIK_GRI, alpha=0.9)
    ax.set_axisbelow(True)

    for bar, deger in zip(barlar, degerler):
        ax.text(
            deger + 1.5,
            bar.get_y() + bar.get_height() / 2,
            f"%{deger:.1f}",
            va="center",
            ha="left",
            fontsize=10.2,
            fontweight="bold",
            color=METIN_KOYU,
        )

    plt.tight_layout()
    plt.savefig(os.path.join(CIKTI_KLASORU, "sekil_6_basarim_metrikleri.png"), dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close()


def main():
    klasoru_sifirla()
    veri = veri_yukle()
    ozet = veri["ozet"]
    detaylar = veri["detaylar"]

    rapor_dosyalarini_kaydet(veri)
    sekil_1_sistem_mimarisi(ozet)
    sekil_2_karmasiklik_matrisi(detaylar)
    sekil_3_kategori_yanit_sureleri(detaylar)
    sekil_4_senaryo_sure_dagilimi(detaylar)
    sekil_5_guvenilir_kaynak_dagilimi()
    sekil_6_basarim_metrikleri(ozet)

    print("=" * 64)
    print(f"GÜNCELLENMİŞ 400 DPI ÇIKTILAR '{CIKTI_KLASORU}/' KLASÖRÜNE KAYDEDİLDİ:")
    for dosya in sorted(os.listdir(CIKTI_KLASORU)):
        print(f"  - {dosya}")
    print("=" * 64)


if __name__ == "__main__":
    main()
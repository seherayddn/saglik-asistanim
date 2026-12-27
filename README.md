# Sağlık Asistanım

**Canlı Uygulama:** [Sağlık Asistanım Web Uygulamasını Aç](https://saglik-asistanim-ai.streamlit.app/)

**Yapay Zekâ Destekli Güvenilir Türkçe Sağlık Bilgilendirme Sistemi**

Sağlık Asistanım; kullanıcıların hastalıklar, belirtiler, tahlil sonuçları ve genel sağlık konularındaki sorularını yalnızca **20 güvenilir tıbbi kaynağa** dayalı Web-RAG mimarisiyle yanıtlayan, **iki katmanlı acil durum (112) koruması**, **sesli soru girişi** ve **PDF/fotoğraf belge analizi** sunan bir bitirme projesi uygulamasıdır.

> **Önemli Tıbbi Uyarı:** Bu uygulama yalnızca genel sağlık bilgilendirmesi ve tıbbi terimlerin sadeleştirilmesi amacıyla geliştirilmiştir. Kesin teşhis koymaz, ilaç veya tedavi önermez ve hekim muayenesinin yerine geçmez. Acil bir sağlık durumunda vakit kaybetmeden **112 Acil Çağrı Merkezi**'ni arayın.

---

## Temel Özellikler

* **20 Güvenilir Kaynaklı Web-RAG:** Sorular önce arama motoruna uygun hâle getirilir (*Query Rewriting*), ardından yalnızca T.C. Sağlık Bakanlığı, WHO, CDC, Mayo Clinic, NHS, Cleveland Clinic, MedlinePlus ve ulusal uzmanlık derneklerini içeren 20 alan adlı beyaz listede (`Tavily` ve `DuckDuckGo`) taranır.
* **İki Katmanlı Güvenlik ve Acil Durum (112) Filtresi:**
  1. **1. Katman (Yerel Anahtar Kelime Filtresi):** Göğüs ağrısı, nefes darlığı, bayılma, inme belirtisi gibi hayati ifadeleri API'ye gitmeden milisaniyeler içinde yakalar.
  2. **2. Katman (LLM Sınıflandırıcı):** Bağlamsal acil durumları, genel sağlık sorularını, kapsam dışı istekleri ve selamlamaları ayrıştırır.
* **Sesli Soru Desteği:** Groq `whisper-large-v3-turbo` modeli ve sessizlik/halüsinasyon filtresi ile sesli sorular metne dönüştürülerek yanıtlanır.
* **Tahlil PDF ve Prospektüs Fotoğrafı Analizi:** Yüklenen PDF belgeleri `pypdf`, tahlil/prospektüs fotoğrafları ise yerel `RapidOCR` motoru ile okunur; tıbbi terimler ve referans aralıkları teşhis koymadan sade Türkçe ile özetlenir.
* **Çoklu Sohbet ve Dışa Aktarma:** Kullanıcılar birden fazla sohbet oturumu yönetebilir ve aktif sohbeti **TXT** veya Türkçe karakter destekli **PDF** olarak indirebilir.
* **Bulut Gizlilik Koruması:** Yerel çalışmada sohbet geçmişi `sohbetler.json` dosyasında saklanırken, bulut dağıtımında her ziyaretçinin verisi yalnızca kendi tarayıcı oturumunda (`session_state`) izole edilir.

---

## Sistem Mimarisi

![Sistem Mimarisi](tez_ciktilari/sekil_1_sistem_mimarisi.png)

---

## Teknoloji Yığını

| Katman | Kullanılan Teknolojiler |
| :--- | :--- |
| **Arayüz** | Streamlit, Özel CSS Sağlık Teması (`.streamlit/config.toml`) |
| **Büyük Dil Modelleri (LLM)** | Groq API — Ana: `openai/gpt-oss-120b`, Yedek: `qwen/qwen3.8-27b` |
| **Web-RAG ve Arama** | `tavily-python`, `ddgs` (DuckDuckGo), 20 Kaynaklı Beyaz Liste |
| **Ses Tanıma (STT)** | Groq `whisper-large-v3-turbo` |
| **Belge ve OCR** | `pypdf`, `rapidocr-onnxruntime`, `Pillow`, `NumPy` |
| **Dışa Aktarma ve Görselleştirme** | `fpdf2` (PDF), `matplotlib` (400 DPI akademik grafikler) |

---

## Sayısal Değerlendirme ve Test Sonuçları

Sistem, 6 acil durum, 8 genel sağlık (Web-RAG), 4 kapsam dışı ve 2 selamlama senaryosundan oluşan **20 senaryoluk** otomatik test seti (`test_degerlendirme.py`) ile değerlendirilmiştir. Detaylı sonuçlara [`tez_ciktilari/test_sonuclari_raporu.md`](tez_ciktilari/test_sonuclari_raporu.md) ve [`tez_ciktilari/test_senaryolari_tablo.csv`](tez_ciktilari/test_senaryolari_tablo.csv) dosyalarından ulaşılabilir.

| Değerlendirme Metriği | Sonuç |
| :--- | :--- |
| **Genel Sınıflandırma Doğruluğu (Accuracy)** | **%100,0** (20/20) |
| **Acil Durum Yakalama Oranı (Recall)** | **%100,0** (6/6 — Kaçırılan FN: 0) |
| **Acil Durum Kesinlik Oranı (Precision)** | **%100,0** |
| **Kapsam Dışı Filtreleme Başarısı** | **%100,0** (4/4) |
| **Web-RAG Kaynak Getirme Oranı** | **%100,0** (8/8 — Soru başına ort. 4,0 kaynak) |
| **Beyaz Liste Alan Adı Uyumu** | **%100,0** (32/32 kaynak) |
| **Ortalama Acil Durum Yanıt Süresi** | **0,45 sn** |
| **Ortalama / Medyan Web-RAG Yanıt Süresi** | **6,47 sn / 4,67 sn** |
| **Genel Ortalama Yanıt Süresi** | **2,83 sn** |

### Değerlendirme Grafikleri

| Karmaşıklık Matrisi | Temel Başarım Metrikleri |
| :---: | :---: |
| ![Karmaşıklık Matrisi](tez_ciktilari/sekil_2_karmasiklik_matrisi.png) | ![Başarım Metrikleri](tez_ciktilari/sekil_6_basarim_metrikleri.png) |

| Kategori Bazlı Yanıt Süreleri | 20 Senaryo Süre Dağılımı |
| :---: | :---: |
| ![Kategori Yanıt Süreleri](tez_ciktilari/sekil_3_kategori_yanit_sureleri.png) | ![Senaryo Süre Dağılımı](tez_ciktilari/sekil_4_senaryo_sure_dagilimi.png) |

| Güvenilir Kaynak Dağılımı (20 Kaynak) |
| :---: |
| ![Güvenilir Kaynak Dağılımı](tez_ciktilari/sekil_5_guvenilir_kaynak_dagilimi.png) |

---

## Proje Yapısı

```text
saglik_asistanim/
├── app.py                        # Streamlit ana web arayüzü
├── asistan.py                    # Web-RAG, Query Rewriting ve LLM yanıt orkestrasyonu
├── guvenlik.py                   # İki katmanlı acil durum (112) ve kapsam sınıflandırıcısı
├── arama.py                      # Tavily ve DuckDuckGo beyaz liste arama modülü
├── ses.py                        # Whisper sesli giriş ve sessizlik filtresi
├── belge.py                      # PDF (pypdf) ve görsel (RapidOCR) tahlil/prospektüs analizi
├── disa_aktar.py                 # Sohbet geçmişini TXT ve PDF olarak dışa aktarma
├── config.py                     # 20 güvenilir kaynak beyaz listesi, modeller ve sabit uyarılar
├── test_degerlendirme.py         # 20 senaryoluk otomatik başarım değerlendirme betiği
├── tez_grafikleri.py             # 400 DPI tez grafikleri ve Markdown/CSV rapor üreticisi
├── tez_ciktilari/                # Üretilen grafikler ve test raporları
├── .streamlit/config.toml        # Sağlık teması renk ayarları
├── requirements.txt              # Python bağımlılıkları
└── packages.txt                  # Bulut ortamı için Linux sistem paketleri
```

---

## Geliştirici

**Seher Aydın** — Fırat Üniversitesi, Yapay Zekâ ve Veri Mühendisliği Bitirme Projesi
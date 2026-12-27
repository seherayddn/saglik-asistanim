# app.py
# Sağlık Asistanım - Streamlit Web Arayüzü

import inspect
import json
import os
import uuid
from datetime import datetime
import streamlit as st

# Streamlit Cloud Secrets anahtarlarını ortam değişkenlerine aktar
try:
    for _anahtar, _deger in st.secrets.items():
        if isinstance(_deger, str):
            os.environ.setdefault(_anahtar, _deger)
except Exception:
    pass

import config
import asistan
import ses
import belge
import disa_aktar

SOHBET_DOSYASI = "sohbetler.json"
BULUT_ORTAMI = os.path.exists("/mount/src") or os.getenv("STREAMLIT_RUNTIME_ENV") == "cloud"

# Sayfa ayarları
st.set_page_config(
    page_title="Sağlık Asistanım",
    page_icon="🩺",
    layout="centered",
)

# Özel arayüz stilleri (sohbet balonları, kaynak kartları, uyarı ve not kutuları)
st.markdown(
    """
    <style>
    /* Sağ üstteki varsayılan Deploy düğmesini gizle */
    .stDeployButton, [data-testid="stAppDeployButton"] {
        display: none !important;
    }

    /* Sohbet mesaj kartları */
    div[data-testid="stChatMessage"] {
        border: 1px solid #e2e8f0;
        border-radius: 0.75rem;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.75rem;
        background-color: #ffffff;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }

    /* Not ve uyarı bloklarının (blockquote) soluk görünmesini engelle */
    div[data-testid="stMarkdownContainer"] blockquote {
        border-left: 4px solid #d97706;
        background-color: #fffbeb;
        padding: 0.75rem 1rem;
        border-radius: 0.4rem;
        color: #1f2937 !important;
        opacity: 1 !important;
        margin: 0.75rem 0;
    }
    div[data-testid="stMarkdownContainer"] blockquote p {
        color: #1f2937 !important;
        opacity: 1 !important;
        margin-bottom: 0;
    }

    /* Kaynak expander kartı */
    div[data-testid="stExpander"] {
        border: 1px solid #cbd5e1;
        border-radius: 0.6rem;
        background-color: #f8fafc;
        margin-top: 0.5rem;
    }

    /* Acil durum (112) uyarı kutusunu belirginleştir */
    div[data-testid="stAlert"][data-baseweb="notification"] {
        border-radius: 0.6rem;
    }

    /* Üst acil durum şeridi */
    .acil-serit {
        background-color: #fef2f2;
        border: 1px solid #fecaca;
        border-left: 5px solid #dc2626;
        color: #991b1b;
        padding: 0.65rem 0.9rem;
        border-radius: 0.5rem;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def sohbetleri_yukle() -> dict:
    """Yerelde kayıtlı sohbetleri diskten yükler; bulutta oturuma özel başlatır."""
    if BULUT_ORTAMI:
        return {}
    if os.path.exists(SOHBET_DOSYASI):
        try:
            with open(SOHBET_DOSYASI, "r", encoding="utf-8") as f:
                veri = json.load(f)
                if isinstance(veri, dict):
                    return veri
        except Exception:
            pass
    return {}


def sohbetleri_kaydet(sohbetler: dict):
    """Yerelde sohbetleri diske JSON olarak kaydeder; bulutta gizlilik için diske yazmaz."""
    if BULUT_ORTAMI:
        return
    with open(SOHBET_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(sohbetler, f, ensure_ascii=False, indent=2)


def yeni_sohbet_olustur(sohbetler: dict) -> str:
    """Yeni boş bir sohbet oluşturur ve kimliğini döndürür."""
    sohbet_id = str(uuid.uuid4())[:8]
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sohbetler[sohbet_id] = {
        "baslik": "Yeni Sohbet",
        "guncelleme": simdi,
        "mesajlar": [],
    }
    sohbetleri_kaydet(sohbetler)
    return sohbet_id


def baslik_olustur(metin: str, max_uzunluk: int = 34) -> str:
    """İlk kullanıcı mesajından kısa sohbet başlığı üretir."""
    temiz = " ".join(metin.strip().split())
    if len(temiz) <= max_uzunluk:
        return temiz
    return temiz[: max_uzunluk - 3].rstrip() + "..."


# Oturum durumunu başlat
if "sohbetler" not in st.session_state:
    st.session_state.sohbetler = sohbetleri_yukle()

if not st.session_state.sohbetler:
    ilk_id = yeni_sohbet_olustur(st.session_state.sohbetler)
    st.session_state.aktif_sohbet_id = ilk_id

if (
    "aktif_sohbet_id" not in st.session_state
    or st.session_state.aktif_sohbet_id not in st.session_state.sohbetler
):
    en_guncel_id = max(
        st.session_state.sohbetler.keys(),
        key=lambda k: st.session_state.sohbetler[k].get("guncelleme", ""),
    )
    st.session_state.aktif_sohbet_id = en_guncel_id

if "secili_ornek" not in st.session_state:
    st.session_state.secili_ornek = None

aktif_sohbet = st.session_state.sohbetler[st.session_state.aktif_sohbet_id]


def soruyu_isle(soru: str):
    """Kullanıcı sorusunu aktif sohbete ekler, yanıt üretir ve kaydeder."""
    sohbet = st.session_state.sohbetler[st.session_state.aktif_sohbet_id]
    mesajlar = sohbet["mesajlar"]

    sohbet_gecmisi = [
        {"role": m["role"], "content": m["content"]}
        for m in mesajlar
    ]

    if not mesajlar:
        sohbet["baslik"] = baslik_olustur(soru)

    mesajlar.append({
        "role": "user",
        "content": soru,
        "kategori": None,
        "kaynaklar": [],
    })

    with st.chat_message("user"):
        st.markdown(soru)

    with st.chat_message("assistant"):
        with st.spinner("Güvenilir tıbbi kaynaklar taranıyor ve yanıt hazırlanıyor..."):
            sonuc = asistan.yanit_uret(soru, sohbet_gecmisi=sohbet_gecmisi)

        if sonuc["kategori"] == "ACIL":
            st.error(sonuc["cevap"])
        else:
            st.markdown(sonuc["cevap"])

        if sonuc["kaynaklar"]:
            with st.expander(f"📚 Kullanılan Güvenilir Kaynaklar ({len(sonuc['kaynaklar'])})"):
                for i, k in enumerate(sonuc["kaynaklar"], 1):
                    st.markdown(f"{i}. [{k['baslik']}]({k['url']}) *({k['motor']})*")

    mesajlar.append({
        "role": "assistant",
        "content": sonuc["cevap"],
        "kategori": sonuc["kategori"],
        "kaynaklar": sonuc["kaynaklar"],
    })
    sohbet["guncelleme"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sohbetleri_kaydet(st.session_state.sohbetler)


def belgeyi_isle(dosya, kullanici_sorusu: str = ""):
    """Yüklenen PDF veya belge fotoğrafını analiz eder ve sohbete kaydeder."""
    sohbet = st.session_state.sohbetler[st.session_state.aktif_sohbet_id]
    mesajlar = sohbet["mesajlar"]

    dosya_adi = dosya.name or "belge"
    dosya_verisi = dosya.getvalue()

    if kullanici_sorusu.strip():
        kullanici_metni = f"📎 **Yüklenen Belge:** `{dosya_adi}`\n\n{kullanici_sorusu.strip()}"
        baslik_metni = kullanici_sorusu.strip()
    else:
        kullanici_metni = f"📎 **Yüklenen Belge:** `{dosya_adi}`"
        baslik_metni = f"Belge: {dosya_adi}"

    if not mesajlar:
        sohbet["baslik"] = baslik_olustur(baslik_metni)

    mesajlar.append({
        "role": "user",
        "content": kullanici_metni,
        "kategori": None,
        "kaynaklar": [],
    })

    with st.chat_message("user"):
        st.markdown(kullanici_metni)

    with st.chat_message("assistant"):
        with st.spinner("Belgeniz okunuyor ve tıbbi terimler sadeleştiriliyor..."):
            try:
                sonuc = belge.belge_analiz_et(
                    dosya_verisi=dosya_verisi,
                    dosya_adi=dosya_adi,
                    kullanici_sorusu=kullanici_sorusu,
                )
            except Exception as hata:
                sonuc = {
                    "cevap": f"Belge incelenirken bir hata oluştu: {hata}",
                    "kategori": "BELGE",
                    "kaynaklar": [],
                }

        st.markdown(sonuc["cevap"])

    mesajlar.append({
        "role": "assistant",
        "content": sonuc["cevap"],
        "kategori": sonuc["kategori"],
        "kaynaklar": [],
    })
    sohbet["guncelleme"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sohbetleri_kaydet(st.session_state.sohbetler)


# --- SOL PANEL (SIDEBAR) ---
with st.sidebar:
    st.title("🩺 Sağlık Asistanım")
    st.caption("Yapay Zekâ Destekli Güvenilir Sağlık Bilgilendirme Sistemi")

    if st.button("➕ Yeni Sohbet", type="primary", use_container_width=True):
        if aktif_sohbet["mesajlar"]:
            yeni_id = yeni_sohbet_olustur(st.session_state.sohbetler)
            st.session_state.aktif_sohbet_id = yeni_id
        st.session_state.secili_ornek = None
        st.rerun()

    st.divider()
    st.subheader("💬 Sohbetler")

    sirali_idler = sorted(
        st.session_state.sohbetler.keys(),
        key=lambda k: st.session_state.sohbetler[k].get("guncelleme", ""),
        reverse=True,
    )

    for sid in sirali_idler:
        s_veri = st.session_state.sohbetler[sid]
        aktif_mi = sid == st.session_state.aktif_sohbet_id
        etiket = f"🟢 {s_veri['baslik']}" if aktif_mi else s_veri["baslik"]

        col_ad, col_sil = st.columns([5, 1])
        with col_ad:
            if st.button(
                etiket,
                key=f"ac_{sid}",
                use_container_width=True,
                type="secondary",
            ):
                st.session_state.aktif_sohbet_id = sid
                st.rerun()
        with col_sil:
            if st.button("🗑️", key=f"sil_{sid}", help="Bu sohbeti sil"):
                del st.session_state.sohbetler[sid]
                if not st.session_state.sohbetler:
                    st.session_state.aktif_sohbet_id = yeni_sohbet_olustur(
                        st.session_state.sohbetler
                    )
                elif st.session_state.aktif_sohbet_id == sid:
                    st.session_state.aktif_sohbet_id = max(
                        st.session_state.sohbetler.keys(),
                        key=lambda k: st.session_state.sohbetler[k].get("guncelleme", ""),
                    )
                sohbetleri_kaydet(st.session_state.sohbetler)
                st.rerun()

    # Sohbeti dışa aktarma butonları (aktif sohbette mesaj varsa)
    if aktif_sohbet["mesajlar"]:
        st.divider()
        st.subheader("📥 Sohbeti İndir")
        dosya_kok = f"saglik_asistanim_{st.session_state.aktif_sohbet_id}"
        col_txt, col_pdf = st.columns(2)
        with col_txt:
            txt_veri = disa_aktar.sohbeti_txt_yap(aktif_sohbet)
            st.download_button(
                label="TXT",
                data=txt_veri.encode("utf-8"),
                file_name=f"{dosya_kok}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with col_pdf:
            pdf_veri = disa_aktar.sohbeti_pdf_yap(aktif_sohbet)
            st.download_button(
                label="PDF",
                data=pdf_veri,
                file_name=f"{dosya_kok}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    st.divider()
    st.subheader("Örnek Sorular")
    ornek_sorular = [
        "D vitamini eksikliği belirtileri nelerdir?",
        "Demir eksikliği anemisi nedir?",
        "Yüksek tansiyonu düşürmek için yaşam tarzında nelere dikkat edilmeli?",
    ]
    for ornek in ornek_sorular:
        if st.button(ornek, use_container_width=True):
            st.session_state.secili_ornek = ornek

    st.divider()
    st.info(config.SORUMLULUK_REDDI)
    st.warning("🚨 **Acil bir sağlık sorunu yaşıyorsanız vakit kaybetmeden 112'yi arayın.**")


# --- ANA EKRAN ---
st.title("🩺 Sağlık Asistanım")
st.caption("Sorularınız yalnızca 20 güvenilir tıbbi kaynak taranarak sade bir dille yanıtlanır.")

st.markdown(
    '<div class="acil-serit">'
    "<strong>Acil Durum Hatırlatması:</strong> Göğüs ağrısı, nefes darlığı, bayılma veya şiddetli travma gibi "
    "acil belirtilerde vakit kaybetmeden <strong>112 Acil Çağrı Merkezi</strong>'ni arayın."
    "</div>",
    unsafe_allow_html=True,
)

if not aktif_sohbet["mesajlar"]:
    st.markdown(
        "Merhaba! Merak ettiğiniz hastalıklar, belirtiler veya genel sağlık konularını aşağıya yazabilir, "
        "mikrofonla sesli sorabilir ya da artı (+) simgesinden tahlil PDF'i veya prospektüs fotoğrafı yükleyebilirsiniz."
    )

for mesaj in aktif_sohbet["mesajlar"]:
    with st.chat_message(mesaj["role"]):
        if mesaj["role"] == "assistant" and mesaj.get("kategori") == "ACIL":
            st.error(mesaj["content"])
        else:
            st.markdown(mesaj["content"])

        if mesaj.get("kaynaklar"):
            with st.expander(f"📚 Kullanılan Güvenilir Kaynaklar ({len(mesaj['kaynaklar'])})"):
                for i, k in enumerate(mesaj["kaynaklar"], 1):
                    st.markdown(f"{i}. [{k['baslik']}]({k['url']}) *({k['motor']})*")

if st.session_state.secili_ornek:
    soru = st.session_state.secili_ornek
    st.session_state.secili_ornek = None
    soruyu_isle(soru)
    st.rerun()

# --- ALT GİRİŞ KUTUSU (BELGE + MİKROFON + GÖNDER) ---
imza = inspect.signature(st.chat_input).parameters
ses_destegi = "accept_audio" in imza
dosya_destegi = "accept_file" in imza

input_parametreleri = {}
if dosya_destegi:
    input_parametreleri["accept_file"] = True
    input_parametreleri["file_type"] = ["pdf", "png", "jpg", "jpeg", "webp"]
if ses_destegi:
    input_parametreleri["accept_audio"] = True

girdi = st.chat_input(
    "Sorunuzu yazın, mikrofonla konuşun veya PDF/fotoğraf ekleyin...",
    **input_parametreleri,
)

if girdi:
    if isinstance(girdi, str):
        metin_soru = girdi.strip()
        ses_dosyasi = None
        dosyalar = []
    else:
        metin_soru = (getattr(girdi, "text", "") or "").strip()
        ses_dosyasi = getattr(girdi, "audio", None)
        dosyalar = list(getattr(girdi, "files", None) or [])

    if ses_dosyasi is not None:
        with st.spinner("Sesiniz metne çevriliyor..."):
            try:
                cozulen = ses.sesi_metne_cevir(
                    ses_dosyasi.getvalue(),
                    dosya_adi=ses_dosyasi.name or "kayit.wav",
                )
            except Exception as hata:
                st.error(f"Ses işlenirken bir hata oluştu: {hata}")
                cozulen = ""

        if cozulen and metin_soru:
            metin_soru = f"{metin_soru} {cozulen}"
        elif cozulen:
            metin_soru = cozulen
        elif not metin_soru and not dosyalar:
            st.warning("Ses anlaşılamadı veya ortam sessizdi, lütfen tekrar deneyin.")

    if dosyalar:
        belgeyi_isle(dosyalar[0], kullanici_sorusu=metin_soru)
        st.rerun()
    elif metin_soru:
        soruyu_isle(metin_soru)
        st.rerun()
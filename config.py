# config.py
# Projenin temel ayarları, model isimleri ve güvenilir tıbbi kaynak listesi

# 1. Yapay Zekâ Model Ayarları (Groq)
ANA_MODEL = "openai/gpt-oss-120b"
YEDEK_MODEL = "qwen/qwen3.8-27b"

# 2. Türkçe Güvenilir Sağlık Kaynakları (Beyaz Liste)
TURKCE_GUVENILIR_KAYNAKLAR = [
    "saglik.gov.tr",            # T.C. Sağlık Bakanlığı
    "hsgm.saglik.gov.tr",       # Halk Sağlığı Genel Müdürlüğü
    "titck.gov.tr",             # Türkiye İlaç ve Tıbbi Cihaz Kurumu (İlaç / Prospektüs)
    "tkd.org.tr",               # Türk Kardiyoloji Derneği
    "toraks.org.tr",            # Türk Toraks Derneği
    "turkdiab.org",             # Türkiye Diyabet Vakfı
    "noroloji.org.tr",          # Türk Nöroloji Derneği
    "turkdermatoloji.org.tr",   # Türk Dermatoloji Derneği
    "psikiyatri.org.tr",        # Türkiye Psikiyatri Derneği
    "acibadem.com.tr",
    "memorial.com.tr",
    "medicana.com.tr",
    "florence.com.tr",
]

# 3. Uluslararası Güvenilir Tıp Kaynakları (İngilizce)
GLOBAL_GUVENILIR_KAYNAKLAR = [
    "mayoclinic.org",
    "medlineplus.gov",
    "who.int",
    "nhs.uk",
    "cdc.gov",
    "clevelandclinic.org",
    "pubmed.ncbi.nlm.nih.gov",
]

# Tüm güvenilir kaynakların birleşik listesi (20 kaynak)
TUM_GUVENILIR_KAYNAKLAR = TURKCE_GUVENILIR_KAYNAKLAR + GLOBAL_GUVENILIR_KAYNAKLAR

# 4. Standart Acil Durum (112) Uyarı Metni
ACIL_DURUM_MESAJI = (
    "⚠️ **ACİL DURUM UYARISI**\n\n"
    "Yazdığınız belirtiler acil tıbbi müdahale gerektiren ciddi bir duruma işaret ediyor olabilir. "
    "Bir yapay zekâ asistanı bu tür durumlarda size yardımcı olamaz.\n\n"
    "Lütfen vakit kaybetmeden:\n"
    "- **112 Acil Çağrı Merkezi'ni arayın**, veya\n"
    "- **En yakın hastanenin Acil Servisine başvurun.**"
)

# 5. Kapsam Dışı Soru Mesajı
KAPSAM_DISI_MESAJI = (
    "Merhaba, ben **Sağlık Asistanım**. Yalnızca sağlık, hastalıklar, belirtiler ve genel tıbbi "
    "bilgilendirme konularında yardımcı olabiliyorum. Sağlıkla ilgili merak ettiğiniz bir konu varsa "
    "memnuniyetle güvenilir kaynaklardan araştırıp yanıtlayabilirim."
)

# 6. Tıbbi Sorumluluk Reddi (Arayüzde sabit gösterilecek)
SORUMLULUK_REDDI = (
    "Bu asistan yalnızca güvenilir kaynaklara dayalı genel sağlık bilgilendirmesi sunar; "
    "tıbbi teşhis koymaz, tedavi veya ilaç önermez. Sağlık sorunlarınız için mutlaka bir hekime başvurunuz."
)
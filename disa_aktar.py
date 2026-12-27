# disa_aktar.py
# Aktif sohbet geçmişini TXT ve Türkçe karakter destekli PDF olarak dışa aktarma modülü

import os
import re
from datetime import datetime
from fpdf import FPDF
import config


def _markdown_temizle(metin: str) -> str:
    """Markdown işaretlerini düz okunabilir metne sadeleştirir."""
    temiz = metin.replace("\r\n", "\n")
    temiz = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", temiz)
    temiz = re.sub(r"^#{1,6}\s*", "", temiz, flags=re.MULTILINE)
    temiz = temiz.replace("**", "").replace("__", "").replace("`", "")
    # PDF fontlarının çizemeyebileceği emojileri sadeleştir
    temiz = re.sub(r"[^\x00-\x7FçÇğĞıİöÖşŞüÜâÂîÎûÛ•–—…°€₺\n]", "", temiz)
    return temiz.strip()


def sohbeti_txt_yap(sohbet: dict) -> str:
    """Sohbet geçmişini düzenli metin (TXT) formatına dönüştürür."""
    tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
    satirlar = [
        "SAĞLIK ASİSTANIM - SOHBET ÖZETİ",
        f"Sohbet Başlığı : {sohbet.get('baslik', 'Sohbet')}",
        f"Oluşturma Tarihi: {tarih}",
        "=" * 60,
        "",
    ]

    for mesaj in sohbet.get("mesajlar", []):
        rol = "KULLANICI" if mesaj.get("role") == "user" else "SAĞLIK ASİSTANIM"
        icerik = _markdown_temizle(mesaj.get("content", ""))
        satirlar.append(f"[{rol}]")
        satirlar.append(icerik)

        kaynaklar = mesaj.get("kaynaklar") or []
        if kaynaklar:
            satirlar.append("Kaynaklar:")
            for i, k in enumerate(kaynaklar, 1):
                satirlar.append(f"  {i}. {k.get('baslik', '')} - {k.get('url', '')}")

        satirlar.append("-" * 60)
        satirlar.append("")

    satirlar.append("ÖNEMLİ UYARI:")
    satirlar.append(config.SORUMLULUK_REDDI)
    return "\n".join(satirlar)


def _unicode_font_bul() -> tuple[str | None, str | None]:
    """Windows ve Linux/Bulut ortamlarında Türkçe destekli TTF font yolunu bulur."""
    adaylar = [
        (r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf"),
        (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\segoeuib.ttf"),
        (r"C:\Windows\Fonts\calibri.ttf", r"C:\Windows\Fonts\calibrib.ttf"),
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ),
        (
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ),
    ]
    for normal, kalin in adaylar:
        if os.path.exists(normal):
            return normal, (kalin if os.path.exists(kalin) else None)
    return None, None


def sohbeti_pdf_yap(sohbet: dict) -> bytes:
    """Sohbet geçmişini Türkçe karakter destekli PDF baytlarına dönüştürür."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    normal_font, kalin_font = _unicode_font_bul()
    if normal_font:
        pdf.add_font("TrFont", "", normal_font)
        if kalin_font:
            pdf.add_font("TrFont", "B", kalin_font)
            kalin_stil = "B"
        else:
            kalin_stil = ""
        font_adi = "TrFont"
    else:
        font_adi = "Helvetica"
        kalin_stil = "B"

    def guvenli(metin: str) -> str:
        if font_adi == "Helvetica":
            donusum = str.maketrans("çÇğĞıİöÖşŞüÜ", "cCgGiIoOsSuU")
            return metin.translate(donusum).encode("latin-1", "ignore").decode("latin-1")
        return metin

    tarih = datetime.now().strftime("%d.%m.%Y %H:%M")

    # Üst başlık
    pdf.set_font(font_adi, kalin_stil, 15)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(0, 9, guvenli("Sağlık Asistanım - Sohbet Özeti"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_adi, "", 9)
    pdf.set_text_color(90, 100, 110)
    pdf.cell(
        0,
        6,
        guvenli(f"Sohbet: {sohbet.get('baslik', 'Sohbet')}  |  Tarih: {tarih}"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(3)
    pdf.set_draw_color(200, 210, 215)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # Mesajlar
    for mesaj in sohbet.get("mesajlar", []):
        kullanici_mi = mesaj.get("role") == "user"
        rol_baslik = "Kullanıcı" if kullanici_mi else "Sağlık Asistanım"

        pdf.set_font(font_adi, kalin_stil, 10)
        if kullanici_mi:
            pdf.set_text_color(30, 64, 175)
        else:
            pdf.set_text_color(15, 118, 110)
        pdf.cell(0, 6, guvenli(rol_baslik), new_x="LMARGIN", new_y="NEXT")

        pdf.set_font(font_adi, "", 10)
        pdf.set_text_color(30, 41, 59)
        icerik = _markdown_temizle(mesaj.get("content", ""))
        pdf.multi_cell(0, 5.5, guvenli(icerik), new_x="LMARGIN", new_y="NEXT")

        kaynaklar = mesaj.get("kaynaklar") or []
        if kaynaklar:
            pdf.ln(1)
            pdf.set_font(font_adi, kalin_stil, 9)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(0, 5, guvenli("Kullanılan Kaynaklar:"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(font_adi, "", 8.5)
            for i, k in enumerate(kaynaklar, 1):
                satir = f"{i}. {k.get('baslik', '')} - {k.get('url', '')}"
                pdf.multi_cell(0, 4.5, guvenli(satir), new_x="LMARGIN", new_y="NEXT")

        pdf.ln(4)

    # Alt sorumluluk reddi
    pdf.set_draw_color(217, 119, 6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_font(font_adi, kalin_stil, 9)
    pdf.set_text_color(146, 64, 14)
    pdf.cell(0, 5, guvenli("Tıbbi Sorumluluk Reddi"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font_adi, "", 8.5)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(0, 4.5, guvenli(config.SORUMLULUK_REDDI), new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())
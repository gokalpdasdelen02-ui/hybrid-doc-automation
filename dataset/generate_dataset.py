from pathlib import Path
from decimal import Decimal
import json

import fitz
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors

# Dosya yolları
BASE_DIR = Path(__file__).resolve().parent

TEST_DIR = BASE_DIR / "test_documents"

DIGITAL_DIR = TEST_DIR / "digital_pdf"
SCANNED_DIR = TEST_DIR / "scanned_pdf"
IMAGES_DIR = TEST_DIR / "images"
RECEIPTS_DIR = TEST_DIR / "receipts"
INVALID_DIR = TEST_DIR / "invalid"

GROUND_TRUTH_PATH = BASE_DIR / "ground_truth.json"

# Türkçe karakter destekli fontlar

FONT_DIR = Path("/System/Library/Fonts/Supplemental")

pdfmetrics.registerFont(TTFont("Arial", str(FONT_DIR / "Arial.ttf")))

pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONT_DIR / "Arial Bold.ttf")))

# Sentetik fatura verileri

INVOICES = [
    {
        "id": "F01",
        "scenario": "Standart e-Fatura",
        "company": "Örnek Teknoloji Ltd.",
        "vendor_tax_id": "1234567890",
        "invoice_number": "TEK2026000000001",
        "invoice_date": "03.12.2026",
        "product": "Kablosuz Klavye",
        "quantity": 2,
        "unit_price": "625.00",
        "tax_rate": 20,
        "template": 1,
    },
    {
        "id": "F02",
        "scenario": "e-Arşiv faturası",
        "company": "Deneme Ofis Malzemeleri A.Ş.",
        "vendor_tax_id": "2345678901",
        "invoice_number": "OFS2026000000002",
        "invoice_date": "05.12.2026",
        "product": "Ofis Koltuğu",
        "quantity": 3,
        "unit_price": "2450.00",
        "tax_rate": 20,
        "template": 2,
    },
    {
        "id": "F03",
        "scenario": "ISO tarih formatı",
        "company": "Örnek Yazılım A.Ş.",
        "vendor_tax_id": "3456789012",
        "invoice_number": "YZL2026000000003",
        "invoice_date": "2026-12-07",
        "product": "Yazılım Lisansı",
        "quantity": 1,
        "unit_price": "12500.00",
        "tax_rate": 20,
        "template": 3,
    },
    {
        "id": "F04",
        "scenario": "İngilizce sayı formatı",
        "company": "Deneme Elektronik Ltd.",
        "vendor_tax_id": "4567890123",
        "invoice_number": "ELK2026000000004",
        "invoice_date": "09/12/2026",
        "product": "LED Monitör",
        "quantity": 2,
        "unit_price": "3499.90",
        "tax_rate": 20,
        "template": 1,
        "number_format": "EN",
    },
    {
        "id": "F05",
        "scenario": "Yüksek tutarlı fatura",
        "company": "Örnek Makine Sanayi A.Ş.",
        "vendor_tax_id": "5678901234",
        "invoice_number": "MKN2026000000005",
        "invoice_date": "11.12.2026",
        "product": "Endüstriyel Makine",
        "quantity": 4,
        "unit_price": "325750.50",
        "tax_rate": 20,
        "template": 2,
    },
    {
        "id": "F06",
        "scenario": "Sıfır KDV",
        "company": "Deneme Eğitim Hizmetleri Ltd.",
        "vendor_tax_id": "6789012345",
        "invoice_number": "EGT2026000000006",
        "invoice_date": "13.12.2026",
        "product": "Örnek Hizmet",
        "quantity": 1,
        "unit_price": "5000.00",
        "tax_rate": 0,
        "template": 3,
    },
    {
        "id": "F07",
        "scenario": "Vade tarihi öncelikli yerleşim",
        "company": "Örnek Lojistik Ltd.",
        "vendor_tax_id": "7890123456",
        "invoice_number": "LOJ2026000000007",
        "invoice_date": "15.12.2026",
        "due_date": "31.12.2026",
        "product": "Nakliye Hizmeti",
        "quantity": 1,
        "unit_price": "8750.00",
        "tax_rate": 20,
        "template": 1,
    },
    {
        "id": "F08",
        "scenario": "Farklı alan yerleşimi",
        "company": "Deneme Mobilya A.Ş.",
        "vendor_tax_id": "8901234567",
        "invoice_number": "MBL2026000000008",
        "invoice_date": "17-12-2026",
        "product": "Çalışma Masası",
        "quantity": 5,
        "unit_price": "1875.40",
        "tax_rate": 20,
        "template": 3,
    },
]

# Sentetik banka dekontları

RECEIPTS = [
    {
        "id": "F17",
        "bank": "Örnek Banka A.Ş.",
        "transaction_type": "HAVALE",
        "transaction_no": "HVL2026000000001",
        "transaction_date": "18.12.2026",
        "sender": "Örnek Teknoloji Ltd.",
        "receiver": "Deneme Ticaret A.Ş.",
        "amount": "7500.00",
        "description": "Ürün ödemesi",
    },
    {
        "id": "F18",
        "bank": "Deneme Finans Bankası",
        "transaction_type": "EFT",
        "transaction_no": "EFT2026000000002",
        "transaction_date": "19.12.2026",
        "sender": "Deneme Yazılım Ltd.",
        "receiver": "Örnek Lojistik A.Ş.",
        "amount": "15750.50",
        "description": "Hizmet bedeli",
    },
]

# Referans doğru değerler
# VKN, Fatura No, Tarih, KDV, Genel Toplam

REFERENCE_VALUES = {
    "F01": ("1234567890", "TEK2026000000001", "03.12.2026", 250.00, 1500.00),
    "F02": ("2345678901", "OFS2026000000002", "05.12.2026", 1470.00, 8820.00),
    "F03": ("3456789012", "YZL2026000000003", "07.12.2026", 2500.00, 15000.00),
    "F04": ("4567890123", "ELK2026000000004", "09.12.2026", 1399.96, 8399.76),
    "F05": ("5678901234", "MKN2026000000005", "11.12.2026", 260600.40, 1563602.40),
    "F06": ("6789012345", "EGT2026000000006", "13.12.2026", 0.00, 5000.00),
    "F07": ("7890123456", "LOJ2026000000007", "15.12.2026", 1750.00, 10500.00),
    "F08": ("8901234567", "MBL2026000000008", "17.12.2026", 1875.40, 11252.40),
    "F19": (None, "TEK2026000000019", "03.12.2026", 250.00, 1500.00),
    "F20": ("1234567890", "TEK2026000000020", None, 250.00, 1500.00),
}


def calculate_amounts(invoice):
    quantity = invoice["quantity"]
    unit_price = Decimal(invoice["unit_price"])
    tax_rate = Decimal(invoice["tax_rate"])

    subtotal = quantity * unit_price

    tax_amount = (subtotal * tax_rate / Decimal("100")).quantize(Decimal("0.01"))

    total_amount = subtotal + tax_amount

    return subtotal, tax_amount, total_amount


def format_amount(value, number_format="TR"):
    formatted = f"{value:,.2f}"

    if number_format == "EN":
        return formatted

    return formatted.translate(str.maketrans({",": ".", ".": ","}))


def draw_template_one(pdf, invoice):
    width, height = A4

    # Fatura başlığı
    pdf.setFont("Arial-Bold", 22)
    pdf.drawString(40, height - 60, "e-FATURA")

    # Satıcı bilgileri
    pdf.setFont("Arial-Bold", 12)
    pdf.drawString(40, height - 110, invoice["company"])

    pdf.setFont("Arial", 10)
    pdf.drawString(40, height - 130, "İstanbul / Türkiye")

    pdf.drawString(40, height - 150, f"VKN: {invoice['vendor_tax_id']}")

    # Fatura bilgileri
    pdf.drawString(330, height - 110, f"Fatura No: {invoice['invoice_number']}")

    if "due_date" in invoice:
        pdf.drawString(330, height - 130, f"Vade Tarihi: {invoice['due_date']}")

    pdf.drawString(330, height - 150, f"Fatura Tarihi: {invoice['invoice_date']}")

    pdf.line(40, height - 180, width - 40, height - 180)


def draw_template_two(pdf, invoice):
    width, height = A4

    # Renkli başlık alanı
    pdf.setFillColor(colors.HexColor("#263B50"))

    pdf.rect(40, height - 90, width - 80, 50, fill=1, stroke=0)

    pdf.setFillColor(colors.white)
    pdf.setFont("Arial-Bold", 18)

    pdf.drawCentredString(width / 2, height - 71, "e-ARŞİV FATURA")

    pdf.setFillColor(colors.black)

    # Firma bilgileri
    pdf.setFont("Arial-Bold", 12)

    pdf.drawString(40, height - 120, invoice["company"])

    pdf.setFont("Arial", 10)

    pdf.drawRightString(
        width - 40, height - 120, f"Vergi No: {invoice['vendor_tax_id']}"
    )

    # Yatay fatura bilgileri
    pdf.drawString(40, height - 155, f"Belge No: {invoice['invoice_number']}")

    pdf.drawRightString(
        width - 40, height - 155, f"Fatura Tarihi: {invoice['invoice_date']}"
    )

    pdf.line(40, height - 180, width - 40, height - 180)


def draw_template_three(pdf, invoice):
    width, height = A4

    # Firma başlığı
    pdf.setFont("Arial-Bold", 17)

    pdf.drawCentredString(width / 2, height - 60, invoice["company"])

    pdf.setFont("Arial", 10)

    pdf.drawCentredString(
        width / 2, height - 82, f"Vergi Kimlik No: {invoice['vendor_tax_id']}"
    )

    pdf.line(40, height - 100, width - 40, height - 100)

    # Fatura başlığı
    pdf.setFont("Arial-Bold", 14)
    pdf.drawString(40, height - 130, "FATURA")

    pdf.setFont("Arial", 10)

    pdf.drawString(40, height - 155, f"Tarih: {invoice['invoice_date']}")

    pdf.drawRightString(
        width - 40, height - 155, f"Fatura No: {invoice['invoice_number']}"
    )

    pdf.line(40, height - 180, width - 40, height - 180)


def draw_invoice_details(pdf, invoice):
    width, height = A4

    subtotal, tax_amount, total_amount = calculate_amounts(invoice)

    number_format = invoice.get("number_format", "TR")

    # Tablo başlık alanı
    pdf.setFillColor(colors.HexColor("#E8ECEF"))

    pdf.rect(40, height - 240, width - 80, 30, fill=1, stroke=0)

    pdf.setFillColor(colors.black)
    pdf.setFont("Arial-Bold", 10)

    pdf.drawString(50, height - 229, "Ürün / Hizmet")
    pdf.drawString(240, height - 229, "Miktar")
    pdf.drawRightString(405, height - 229, "Birim Fiyat")
    pdf.drawRightString(545, height - 229, "Tutar")

    # Ürün bilgileri
    pdf.setFont("Arial", 10)

    pdf.drawString(50, height - 265, invoice["product"])

    pdf.drawString(250, height - 265, str(invoice["quantity"]))

    pdf.drawRightString(
        405, height - 265, format_amount(Decimal(invoice["unit_price"]), number_format)
    )

    pdf.drawRightString(545, height - 265, format_amount(subtotal, number_format))

    pdf.line(40, height - 285, width - 40, height - 285)

    # Finansal bilgiler
    pdf.setFont("Arial", 11)

    pdf.drawRightString(
        545, height - 330, f"Ara Toplam: {format_amount(subtotal, number_format)} TL"
    )

    pdf.drawRightString(545, height - 355, f"KDV Oranı: %{invoice['tax_rate']}")

    pdf.drawRightString(
        545,
        height - 380,
        f"Hesaplanan KDV: {format_amount(tax_amount, number_format)} TL",
    )

    pdf.line(300, height - 395, 545, height - 395)

    pdf.setFont("Arial-Bold", 13)

    pdf.drawRightString(
        545,
        height - 420,
        f"Genel Toplam: {format_amount(total_amount, number_format)} TL",
    )

    # Test belgesi açıklaması
    pdf.setFillColor(colors.grey)
    pdf.setFont("Arial", 9)

    pdf.drawCentredString(
        width / 2, 50, "Bu belge yalnızca yazılım testi amacıyla üretilmiştir."
    )

    pdf.drawCentredString(
        width / 2, 35, "Sentetik test verisidir. Mali geçerliliği yoktur."
    )


def generate_invoice_pdf(invoice):
    filename = f"{invoice['id']}_invoice.pdf"
    output_path = DIGITAL_DIR / filename

    pdf = canvas.Canvas(str(output_path), pagesize=A4)

    template = invoice["template"]

    if template == 1:
        draw_template_one(pdf, invoice)

    elif template == 2:
        draw_template_two(pdf, invoice)

    elif template == 3:
        draw_template_three(pdf, invoice)

    else:
        raise ValueError("Geçersiz fatura şablonu")

    draw_invoice_details(pdf, invoice)

    pdf.showPage()
    pdf.save()

    print(f"Oluşturuldu: {filename}")


def pdf_to_image(pdf_path, dpi=200):
    with fitz.open(pdf_path) as document:
        page = document[0]

        pixmap = page.get_pixmap(dpi=dpi, colorspace=fitz.csRGB, alpha=False)

        image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)

        return image


def generate_scanned_pdfs():

    SCANNED_DIR.mkdir(parents=True, exist_ok=True)

    for i in range(1, 5):

        source_path = DIGITAL_DIR / f"F{i:02d}_invoice.pdf"

        output_path = SCANNED_DIR / f"F{i + 8:02d}_scanned.pdf"

        image = pdf_to_image(source_path)

        image.save(output_path, "PDF", resolution=200.0, quality=95)

        print(f"Oluşturuldu: {output_path.name}")


def generate_image_invoices():

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    for i in range(5, 9):

        source_path = DIGITAL_DIR / f"F{i:02d}_invoice.pdf"

        image = pdf_to_image(source_path)

        if i <= 6:
            output_path = IMAGES_DIR / f"F{i + 8:02d}_invoice.png"

            image.save(output_path, "PNG")

        else:
            output_path = IMAGES_DIR / f"F{i + 8:02d}_invoice.jpg"

            image.save(output_path, "JPEG", quality=90)

        print(f"Oluşturuldu: {output_path.name}")


def generate_receipt_pdf(receipt):

    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{receipt['id']}_receipt.pdf"
    output_path = RECEIPTS_DIR / filename

    pdf = canvas.Canvas(str(output_path), pagesize=A4)

    width, height = A4

    # Banka başlığı
    pdf.setFillColor(colors.HexColor("#183B56"))

    pdf.rect(40, height - 100, width - 80, 60, fill=1, stroke=0)

    pdf.setFillColor(colors.white)
    pdf.setFont("Arial-Bold", 18)

    pdf.drawString(55, height - 76, receipt["bank"])

    # Dekont başlığı
    pdf.setFillColor(colors.black)
    pdf.setFont("Arial-Bold", 16)

    pdf.drawCentredString(
        width / 2, height - 145, f"{receipt['transaction_type']} DEKONTU"
    )

    # İşlem bilgileri
    pdf.setFont("Arial", 11)

    pdf.drawString(50, height - 190, f"İşlem No: {receipt['transaction_no']}")

    pdf.drawString(50, height - 215, f"İşlem Tarihi: {receipt['transaction_date']}")

    pdf.line(40, height - 240, width - 40, height - 240)

    # Gönderen ve alıcı bilgileri
    pdf.drawString(50, height - 275, f"Gönderen: {receipt['sender']}")

    pdf.drawString(50, height - 305, f"Alıcı: {receipt['receiver']}")

    pdf.drawString(50, height - 335, f"Açıklama: {receipt['description']}")

    pdf.line(40, height - 360, width - 40, height - 360)

    # İşlem tutarı
    amount = format_amount(Decimal(receipt["amount"]))

    if receipt["transaction_type"] == "HAVALE":
        amount_label = "İşlem Tutarı"
    else:
        amount_label = "Gönderilen Tutar"

    pdf.setFont("Arial-Bold", 14)

    pdf.drawRightString(545, height - 405, f"{amount_label}: {amount} TL")

    # Test belgesi açıklaması
    pdf.setFillColor(colors.grey)
    pdf.setFont("Arial", 9)

    pdf.drawCentredString(
        width / 2, 50, "Sentetik banka dekontudur. Gerçek bir işlem içermez."
    )

    pdf.showPage()
    pdf.save()

    print(f"Oluşturuldu: {filename}")


def generate_invalid_invoices():

    INVALID_DIR.mkdir(parents=True, exist_ok=True)

    # F19 - VKN bilgisi eksik fatura
    missing_vkn = INVOICES[0].copy()

    missing_vkn["id"] = "F19"
    missing_vkn["vendor_tax_id"] = ""
    missing_vkn["invoice_number"] = "TEK2026000000019"

    # F20 - Geçersiz tarihli fatura
    invalid_date = INVOICES[0].copy()

    invalid_date["id"] = "F20"
    invalid_date["invoice_date"] = "31.02.2026"
    invalid_date["invoice_number"] = "TEK2026000000020"

    invalid_invoices = [missing_vkn, invalid_date]

    for invoice in invalid_invoices:

        filename = f"{invoice['id']}_invalid.pdf"
        output_path = INVALID_DIR / filename

        pdf = canvas.Canvas(str(output_path), pagesize=A4)

        draw_template_one(pdf, invoice)
        draw_invoice_details(pdf, invoice)

        pdf.showPage()
        pdf.save()

        print(f"Oluşturuldu: {filename}")


def generate_ground_truth():

    ground_truth = []

    # F01-F16 faturaları
    for i in range(1, 17):

        document_id = f"F{i:02d}"

        if i <= 8:
            source_id = document_id
            category = "digital_pdf"
            filename = f"{document_id}_invoice.pdf"
            routing = "DIGITAL_PDF"

        elif i <= 12:
            source_id = f"F{i - 8:02d}"
            category = "scanned_pdf"
            filename = f"{document_id}_scanned.pdf"
            routing = "OCR_PIPELINE"

        elif i <= 14:
            source_id = f"F{i - 8:02d}"
            category = "images"
            filename = f"{document_id}_invoice.png"
            routing = "OCR_PIPELINE"

        else:
            source_id = f"F{i - 8:02d}"
            category = "images"
            filename = f"{document_id}_invoice.jpg"
            routing = "OCR_PIPELINE"

        vkn, number, date, tax, total = REFERENCE_VALUES[source_id]

        ground_truth.append(
            {
                "document_id": document_id,
                "source_id": source_id,
                "document_type": "invoice",
                "category": category,
                "filename": filename,
                "expected_routing": routing,
                "expected_fields": {
                    "vendor_tax_id": vkn,
                    "invoice_number": number,
                    "invoice_date": date,
                    "tax_amount": tax,
                    "total_amount": total,
                },
            }
        )

    # F17-F18 banka dekontları
    receipt_references = {
        "F17": ("HVL2026000000001", "18.12.2026", 7500.00),
        "F18": ("EFT2026000000002", "19.12.2026", 15750.50),
    }

    for document_id, values in receipt_references.items():

        number, date, total = values

        ground_truth.append(
            {
                "document_id": document_id,
                "source_id": document_id,
                "document_type": "bank_receipt",
                "category": "receipts",
                "filename": f"{document_id}_receipt.pdf",
                "expected_routing": "DIGITAL_PDF",
                "expected_fields": {
                    "invoice_number": number,
                    "invoice_date": date,
                    "total_amount": total,
                },
            }
        )

    # F19-F20 eksik ve hatalı faturalar
    for document_id in ["F19", "F20"]:

        vkn, number, date, tax, total = REFERENCE_VALUES[document_id]

        ground_truth.append(
            {
                "document_id": document_id,
                "source_id": document_id,
                "document_type": "invalid_invoice",
                "category": "invalid",
                "filename": f"{document_id}_invalid.pdf",
                "expected_routing": "DIGITAL_PDF",
                "expected_manual_review": True,
                "expected_fields": {
                    "vendor_tax_id": vkn,
                    "invoice_number": number,
                    "invoice_date": date,
                    "tax_amount": tax,
                    "total_amount": total,
                },
            }
        )

    # JSON dosyasına kaydet
    with open(GROUND_TRUTH_PATH, "w", encoding="utf-8") as file:
        json.dump(ground_truth, file, ensure_ascii=False, indent=4)

    print(f"Ground truth oluşturuldu: {len(ground_truth)} belge")


if __name__ == "__main__":

    DIGITAL_DIR.mkdir(parents=True, exist_ok=True)

    # Dijital PDF faturalar
    for invoice in INVOICES:
        generate_invoice_pdf(invoice)

    print("8 adet dijital PDF fatura oluşturuldu.")

    # Taranmış PDF faturalar
    generate_scanned_pdfs()

    print("4 adet taranmış PDF oluşturuldu.")

    # PNG ve JPEG faturalar
    generate_image_invoices()

    print("4 adet görüntü faturası oluşturuldu.")

    # Banka dekontları
    for receipt in RECEIPTS:
        generate_receipt_pdf(receipt)

    print("2 adet banka dekontu oluşturuldu.")

    # Eksik ve hatalı faturalar
    generate_invalid_invoices()

    print("2 adet eksik veya hatalı fatura oluşturuldu.")

    print("Toplam 20 test belgesi hazır.")

    # Referans doğru değerleri oluştur
    generate_ground_truth()

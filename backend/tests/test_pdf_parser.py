import pytest

from backend.app.services.pdf_parser import FinancialTextExtractor


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1234.56", 1234.56),
        ("1234,56", 1234.56),
        ("1.234,56", 1234.56),
        ("1,234.56", 1234.56),
        ("1.234.567,89", 1234567.89),
        ("1,234,567.89", 1234567.89),
        ("1234", 1234.0),
        ("0", 0.0),
        ("0.00", 0.0),
        ("0,00", 0.0),
        ("0.56", 0.56),
        ("0,56", 0.56),
        ("12.5", 12.5),
        ("12,5", 12.5),
        (" 1234.56 ", 1234.56),
        ("1.234", 1234.0),
        ("1,234", 1234.0),
        ("1.234.567", 1234567.0),
        ("1,234,567", 1234567.0),
    ],
)
def test_parse_amount_supports_decimal_and_thousands_separators(text, expected):
    assert FinancialTextExtractor._parse_amount(text) == expected


@pytest.mark.parametrize(
    "text",
    ["", "abc", ".", ",", "12..34", "1,23,456.78", "1.23.456,78", "1.234,5,6"],
)
def test_parse_amount_rejects_malformed_values(text):
    assert FinancialTextExtractor._parse_amount(text) is None


def invoice_text(total, tax):
    return (
        "VKN: 1234567890\n"
        "Fatura No: ABC2026000000001\n"
        "Tarih: 18.11.2026\n"
        f"Genel Toplam: {total}\n"
        f"Hesaplanan KDV: {tax}\n"
    )


@pytest.mark.parametrize(
    ("total", "tax"),
    [
        ("1234.56", "234.56"),
        ("1.234,56", "234,56"),
        ("1,234.56", "234.56"),
        ("1 234,56", "234,56"),
    ],
)
def test_extract_fields_preserves_total_and_tax(total, tax):
    fields, confidence = FinancialTextExtractor.extract_fields(
        invoice_text(total, tax), base_confidence=0.99
    )

    assert fields == {
        "vendor_tax_id": "1234567890",
        "invoice_number": "ABC2026000000001",
        "invoice_date": "18.11.2026",
        "total_amount": 1234.56,
        "tax_amount": 234.56,
    }
    assert confidence == 0.99


def test_invalid_amount_reduces_confidence_instead_of_becoming_zero():
    fields, confidence = FinancialTextExtractor.extract_fields(
        invoice_text("12..34", "234.56"), base_confidence=0.99
    )

    assert fields["total_amount"] is None
    assert confidence == 0.891


def test_valid_zero_amounts_still_count_as_extracted_fields():
    fields, confidence = FinancialTextExtractor.extract_fields(
        invoice_text("0.00", "0,00"), base_confidence=0.99
    )

    assert fields["total_amount"] == 0.0
    assert fields["tax_amount"] == 0.0
    assert confidence == 0.99


def test_extract_fields_rejects_invalid_calendar_date():
    text = invoice_text("1234.56", "234,56").replace("18.11.2026", "31.02.2026")

    fields, _ = FinancialTextExtractor.extract_fields(text)

    assert fields["invoice_date"] is None


def test_extract_fields_accepts_iso_date():
    text = invoice_text("1234.56", "234,56").replace("18.11.2026", "2026-12-03")

    fields, _ = FinancialTextExtractor.extract_fields(text)

    assert fields["invoice_date"] == "2026-12-03"


def test_extract_fields_prefers_invoice_date():
    text = invoice_text("1234.56", "234,56").replace(
        "Tarih: 18.11.2026",
        "Vade Tarihi: 31.12.2026\nFatura Tarihi: 03.12.2026",
    )

    fields, _ = FinancialTextExtractor.extract_fields(text)

    assert fields["invoice_date"] == "03.12.2026"

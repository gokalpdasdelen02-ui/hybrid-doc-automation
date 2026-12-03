import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple


class FinancialTextExtractor:
    """Ham metin içerisinden kurumsal fatura/dekont alanlarını ayrıştırır."""

    VKN_PATTERN = r"(?:VKN|Vergi\s*No|TCKN)[:\s]*([0-9]{10,11})"
    INVOICE_NO_PATTERN = r"(?:Fatura\s*No|Belge\s*No)[:\s]*([A-Z0-9]{3}20[0-9]{11})"
    DATE_PATTERN = (
        r"(?<![0-9])"
        r"(20[0-9]{2}-[0-9]{2}-[0-9]{2}|[0-9]{2}[./-][0-9]{2}[./-]20[0-9]{2})"
        r"(?![0-9])"
    )
    AMOUNT_PATTERN = r"([0-9.,]+(?: +[0-9][0-9.,]*)*)"
    TOTAL_PATTERN = (
        rf"(?:Genel\s*Toplam|Ödenecek\s*Tutar|Toplam\s*Tutar)[:\s]*{AMOUNT_PATTERN}"
    )
    TAX_PATTERN = rf"(?:Hesaplanan\s*KDV|Toplam\s*KDV|KDV)[:\s]*{AMOUNT_PATTERN}"

    @staticmethod
    def _parse_amount(val: str) -> Optional[float]:
        """En fazla iki ondalık basamağı ve üçlü binlik gruplarını kabul eder.

        Tek ayırıcıdan sonra üç basamak varsa binlik grubu kabul edilir.
        Geçersiz tutarlar, gerçek sıfır tutarlarından ayrılmak için None döner.
        """
        value = val.strip()

        if re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", value):
            # Binlik ayırıcı yok: 1234,56 veya 1234.56.
            normalized = value.replace(",", ".")
        elif re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{3})+(?:,[0-9]{1,2})?", value):
            # Türkçe biçim: 1.234,56 veya 1.234.
            normalized = value.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]{1,2})?", value):
            # İngilizce biçim: 1,234.56 veya 1,234.
            normalized = value.replace(",", "")
        elif re.fullmatch(r"[0-9]{1,3}(?: +[0-9]{3})+(?:[.,][0-9]{1,2})?", value):
            normalized = value.replace(" ", "").replace(",", ".")
        else:
            return None

        return float(normalized)

    @staticmethod
    def _validate_date(value: str) -> Optional[str]:
        normalized = value.replace("/", ".").replace("-", ".")
        first_part = normalized.split(".", 1)[0]
        date_format = "%Y.%m.%d" if len(first_part) == 4 else "%d.%m.%Y"
        try:
            datetime.strptime(normalized, date_format)
        except ValueError:
            return None
        return value

    @classmethod
    def extract_fields(
        cls, raw_text: str, base_confidence: float = 0.98
    ) -> Tuple[Dict[str, Any], float]:
        vkn_match = re.search(cls.VKN_PATTERN, raw_text, re.IGNORECASE)
        inv_match = re.search(cls.INVOICE_NO_PATTERN, raw_text, re.IGNORECASE)
        invoice_date_label = re.search(
            r"\bFatura\s+Tarihi\b\s*:?\s*", raw_text, re.IGNORECASE
        )
        if invoice_date_label:
            text_after_label = raw_text[invoice_date_label.end():]
            date_match = re.match(cls.DATE_PATTERN, text_after_label)
        else:
            date_match = re.search(cls.DATE_PATTERN, raw_text)
        total_match = re.search(cls.TOTAL_PATTERN, raw_text, re.IGNORECASE)
        tax_match = re.search(cls.TAX_PATTERN, raw_text, re.IGNORECASE)

        extracted = {
            "vendor_tax_id": vkn_match.group(1) if vkn_match else None,
            "invoice_number": inv_match.group(1) if inv_match else None,
            "invoice_date": cls._validate_date(date_match.group(1)) if date_match else None,
            "total_amount": (
                cls._parse_amount(total_match.group(1)) if total_match else None
            ),
            "tax_amount": cls._parse_amount(tax_match.group(1)) if tax_match else None,
        }

        found_count = sum(1 for v in extracted.values() if v is not None)
        completeness_ratio = found_count / len(extracted)
        final_confidence = round(base_confidence * (0.5 + 0.5 * completeness_ratio), 4)

        return extracted, final_confidence

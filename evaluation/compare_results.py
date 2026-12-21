import json

from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

import statistics

# Dosya yolları
BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "evaluation" / "results"

GROUND_TRUTH_PATH = BASE_DIR / "dataset" / "ground_truth.json"

CPU_RESULTS_PATH = RESULTS_DIR / "cpu_results.json"

GPU_RESULTS_PATH = RESULTS_DIR / "gpu_results.json"


def load_json(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_date(value):

    if value is None:
        return None

    date_formats = ["%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"]

    for date_format in date_formats:

        try:
            date = datetime.strptime(str(value).strip(), date_format)

            return date.strftime("%d.%m.%Y")

        except ValueError:
            continue

    raise ValueError(f"Geçersiz tarih: {value}")


def compare_field(field_name, expected, actual):

    # Eksik değerlerin kontrolü
    if expected is None or actual is None:
        return expected is None and actual is None

    # Tarih karşılaştırması
    if field_name == "invoice_date":

        try:
            return normalize_date(expected) == normalize_date(actual)

        except ValueError:
            return False

    # Finansal değerlerin karşılaştırılması
    if field_name in ("tax_amount", "total_amount"):

        try:
            expected_amount = Decimal(str(expected))
            actual_amount = Decimal(str(actual))

            return expected_amount == actual_amount

        except InvalidOperation:
            return False

    # Metinsel değerlerin karşılaştırılması
    return str(expected).strip() == str(actual).strip()


def compare_results(ground_truth, results):

    results_by_id = {result["document_id"]: result for result in results}

    comparisons = []

    for reference in ground_truth:

        document_id = reference["document_id"]

        result = results_by_id.get(document_id)

        if result is None:
            raise ValueError(f"Analiz sonucu eksik: {document_id}")

        expected_fields = reference["expected_fields"]

        actual_fields = result["extracted_fields"]

        field_results = {}

        for field_name, expected in expected_fields.items():

            actual = actual_fields.get(field_name)

            is_correct = (
                result["success"]
                and field_name in actual_fields
                and compare_field(field_name, expected, actual)
            )

            field_results[field_name] = {
                "expected": expected,
                "actual": actual,
                "correct": is_correct,
            }

        correct_count = sum(1 for field in field_results.values() if field["correct"])

        total_count = len(field_results)

        accuracy = round(correct_count / total_count * 100, 2)

        comparisons.append(
            {
                "document_id": document_id,
                "document_type": reference["document_type"],
                "category": reference["category"],
                "routing_path": result["routing_path"],
                "routing_correct": (
                    reference["expected_routing"] == result["routing_path"]
                ),
                "field_results": field_results,
                "correct_count": correct_count,
                "total_count": total_count,
                "accuracy": accuracy,
                "processing_time_ms": result["processing_time_ms"],
                "confidence_score": result["confidence_score"],
                "requires_manual_review": result["requires_manual_review"],
            }
        )

    return comparisons


def print_comparisons(comparisons, device):

    print(f"\n--- {device} KARŞILAŞTIRMA SONUÇLARI ---\n")

    for doc in comparisons:

        print(
            f"{doc['document_id']} | "
            f"Doğru: {doc['correct_count']}/{doc['total_count']} | "
            f"Başarı: %{doc['accuracy']:.2f}"
        )

        for field_name, field in doc["field_results"].items():

            if not field["correct"]:

                print(
                    f"  HATALI: {field_name} | "
                    f"Beklenen: {field['expected']} | "
                    f"Gerçekleşen: {field['actual']}"
                )


def save_comparisons(comparisons, filename):

    output_path = RESULTS_DIR / filename

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(comparisons, file, ensure_ascii=False, indent=4)

    print(f"\nKaydedildi: {filename}")


def calculate_accuracy(documents):

    correct = sum(doc["correct_count"] for doc in documents)

    total = sum(doc["total_count"] for doc in documents)

    accuracy = round((correct / total) * 100, 2) if total else None

    return {"correct": correct, "total": total, "accuracy": accuracy}


def calculate_category_accuracy(comparisons):

    categories = ["digital_pdf", "scanned_pdf", "images", "receipts", "invalid"]

    category_results = {}

    for category in categories:

        documents = [doc for doc in comparisons if doc["category"] == category]

        category_results[category] = calculate_accuracy(documents)

    return category_results


def calculate_field_accuracy(comparisons):

    field_names = [
        "vendor_tax_id",
        "invoice_number",
        "invoice_date",
        "tax_amount",
        "total_amount",
    ]

    field_results = {}

    invoices = [doc for doc in comparisons if doc["document_type"] == "invoice"]

    for field_name in field_names:

        correct = 0
        total = 0

        for doc in invoices:

            field = doc["field_results"][field_name]

            total += 1

            if field["correct"]:
                correct += 1

        field_results[field_name] = {
            "correct": correct,
            "total": total,
            "accuracy": round(correct / total * 100, 2) if total else None,
        }

    return field_results


def calculate_performance(comparisons):

    digital_times = [
        doc["processing_time_ms"]
        for doc in comparisons
        if doc["category"] == "digital_pdf" and doc["processing_time_ms"] is not None
    ]

    ocr_times = [
        doc["processing_time_ms"]
        for doc in comparisons
        if doc["routing_path"] == "OCR_PIPELINE"
        and doc["processing_time_ms"] is not None
    ]

    return {
        "digital_average_ms": (
            round(statistics.mean(digital_times), 2) if digital_times else None
        ),
        "ocr_average_ms": round(statistics.mean(ocr_times), 2) if ocr_times else None,
        "ocr_first_ms": ocr_times[0] if ocr_times else None,
        "ocr_warm_average_ms": (
            round(statistics.mean(ocr_times[1:]), 2) if len(ocr_times) > 1 else None
        ),
        "ocr_median_ms": round(statistics.median(ocr_times), 2) if ocr_times else None,
    }


def calculate_metrics(comparisons):

    invoices = [doc for doc in comparisons if doc["document_type"] == "invoice"]

    routing_correct = sum(1 for doc in comparisons if doc["routing_correct"])

    automatic = sum(1 for doc in comparisons if doc["requires_manual_review"] is False)

    manual = sum(1 for doc in comparisons if doc["requires_manual_review"] is True)

    total_documents = len(comparisons)

    return {
        "total_documents": total_documents,
        "overall_accuracy": calculate_accuracy(comparisons),
        "invoice_accuracy": calculate_accuracy(invoices),
        "category_accuracy": calculate_category_accuracy(comparisons),
        "field_accuracy": calculate_field_accuracy(comparisons),
        "performance": calculate_performance(comparisons),
        "routing_accuracy": (
            round(routing_correct / total_documents * 100, 2)
            if total_documents
            else None
        ),
        "automatic_approval": automatic,
        "manual_review": manual,
    }


def print_metrics(metrics, device):

    print(f"\n{'=' * 50}")
    print(f"{device} PERFORMANS VE BAŞARI RAPORU")
    print("=" * 50)

    print(f"Toplam belge: {metrics['total_documents']}")

    print(f"Genel başarı: " f"%{metrics['overall_accuracy']['accuracy']}")

    print(f"Fatura doğruluğu: " f"%{metrics['invoice_accuracy']['accuracy']}")

    print(f"Yönlendirme doğruluğu: " f"%{metrics['routing_accuracy']}")

    print("\n--- KATEGORİ BAŞARILARI ---")

    for category, result in metrics["category_accuracy"].items():

        print(
            f"{category}: "
            f"{result['correct']}/{result['total']} "
            f"(%{result['accuracy']})"
        )

    print("\n--- ALAN BAŞARILARI ---")

    for field, result in metrics["field_accuracy"].items():

        print(
            f"{field}: "
            f"{result['correct']}/{result['total']} "
            f"(%{result['accuracy']})"
        )

    print("\n--- PERFORMANS ---")

    for name, value in metrics["performance"].items():
        print(f"{name}: {value} ms")

    print("\n--- ONAY DURUMLARI ---")

    print(f"Otomatik onay: {metrics['automatic_approval']}")

    print(f"Manuel onay: {metrics['manual_review']}")


if __name__ == "__main__":

    # JSON dosyalarını oku
    ground_truth = load_json(GROUND_TRUTH_PATH)

    cpu_results = load_json(CPU_RESULTS_PATH)

    gpu_results = load_json(GPU_RESULTS_PATH)

    # CPU karşılaştırması
    cpu_comparisons = compare_results(ground_truth, cpu_results)

    # GPU karşılaştırması
    gpu_comparisons = compare_results(ground_truth, gpu_results)

    # Terminal çıktıları
    print_comparisons(cpu_comparisons, "CPU")

    print_comparisons(gpu_comparisons, "GPU")

    # Sonuçları kaydet
    save_comparisons(cpu_comparisons, "cpu_comparisons.json")

    save_comparisons(gpu_comparisons, "gpu_comparisons.json")

    # Başarı metriklerini hesapla
    cpu_metrics = calculate_metrics(cpu_comparisons)

    gpu_metrics = calculate_metrics(gpu_comparisons)

    # Metrikleri terminalde göster
    print_metrics(cpu_metrics, "CPU")

    print_metrics(gpu_metrics, "GPU")

    # Metrikleri JSON olarak kaydet
    save_comparisons(cpu_metrics, "cpu_metrics.json")

    save_comparisons(gpu_metrics, "gpu_metrics.json")

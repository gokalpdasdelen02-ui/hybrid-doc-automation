import csv
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "evaluation" / "results"


def load_json(filename):

    file_path = RESULTS_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def format_number(value):

    if value is None:
        return ""

    return f"{value:.2f}".replace(".", ",")


def save_csv(filename, headers, rows):

    output_path = RESULTS_DIR / filename

    with open(output_path, "w", newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file, delimiter=";")

        writer.writerow(headers)
        writer.writerows(rows)

    print(f"Oluşturuldu: {filename}")


def export_document_results(cpu_data, gpu_data):

    headers = [
        "Cihaz",
        "Belge ID",
        "Kategori",
        "İşleme Yöntemi",
        "Doğru Alan",
        "Toplam Alan",
        "Doğruluk (%)",
        "Güven Skoru (%)",
        "İşlem Süresi (ms)",
        "Onay Durumu",
    ]

    rows = []

    for device, documents in [("CPU", cpu_data), ("GPU", gpu_data)]:

        for doc in documents:

            if doc["requires_manual_review"] is None:
                status = "İşlem Hatası"

            elif doc["requires_manual_review"]:
                status = "Manuel Onay Bekliyor"

            else:
                status = "Otomatik Onay"

            confidence = doc["confidence_score"]

            rows.append(
                [
                    device,
                    doc["document_id"],
                    doc["category"],
                    doc["routing_path"],
                    doc["correct_count"],
                    doc["total_count"],
                    format_number(doc["accuracy"]),
                    format_number(confidence * 100 if confidence is not None else None),
                    format_number(doc["processing_time_ms"]),
                    status,
                ]
            )

    save_csv("document_results.csv", headers, rows)


def export_field_accuracy(cpu_metrics, gpu_metrics):

    headers = ["Finansal Alan", "CPU Doğruluk (%)", "GPU Doğruluk (%)"]

    field_labels = {
        "vendor_tax_id": "Satıcı VKN",
        "invoice_number": "Fatura Numarası",
        "invoice_date": "Fatura Tarihi",
        "tax_amount": "KDV Tutarı",
        "total_amount": "Genel Toplam",
    }

    rows = []

    for field, label in field_labels.items():

        cpu_accuracy = cpu_metrics["field_accuracy"][field]["accuracy"]

        gpu_accuracy = gpu_metrics["field_accuracy"][field]["accuracy"]

        rows.append([label, format_number(cpu_accuracy), format_number(gpu_accuracy)])

    save_csv("field_accuracy.csv", headers, rows)


def export_performance(cpu_metrics, gpu_metrics):

    headers = ["Metrik", "CPU", "GPU (MPS)"]

    metric_labels = {
        "digital_average_ms": "Ortalama Dijital PDF Süresi (ms)",
        "ocr_average_ms": "Ortalama OCR Süresi (ms)",
        "ocr_first_ms": "İlk OCR Süresi (ms)",
        "ocr_warm_average_ms": "İlk İşlem Hariç OCR Ortalaması (ms)",
        "ocr_median_ms": "OCR Medyan Süresi (ms)",
    }

    rows = []

    for key, label in metric_labels.items():

        rows.append(
            [
                label,
                format_number(cpu_metrics["performance"][key]),
                format_number(gpu_metrics["performance"][key]),
            ]
        )

    rows.append(
        [
            "Genel Alan Başarısı (%)",
            format_number(cpu_metrics["overall_accuracy"]["accuracy"]),
            format_number(gpu_metrics["overall_accuracy"]["accuracy"]),
        ]
    )

    rows.append(
        [
            "Fatura Doğruluğu (%)",
            format_number(cpu_metrics["invoice_accuracy"]["accuracy"]),
            format_number(gpu_metrics["invoice_accuracy"]["accuracy"]),
        ]
    )

    rows.append(
        [
            "Yönlendirme Doğruluğu (%)",
            format_number(cpu_metrics["routing_accuracy"]),
            format_number(gpu_metrics["routing_accuracy"]),
        ]
    )

    rows.append(
        [
            "Otomatik Onay Sayısı",
            cpu_metrics["automatic_approval"],
            gpu_metrics["automatic_approval"],
        ]
    )

    rows.append(
        [
            "Manuel Onay Sayısı",
            cpu_metrics["manual_review"],
            gpu_metrics["manual_review"],
        ]
    )

    save_csv("performance_summary.csv", headers, rows)


if __name__ == "__main__":

    cpu_data = load_json("cpu_comparisons.json")
    gpu_data = load_json("gpu_comparisons.json")

    cpu_metrics = load_json("cpu_metrics.json")
    gpu_metrics = load_json("gpu_metrics.json")

    export_document_results(cpu_data, gpu_data)

    export_field_accuracy(cpu_metrics, gpu_metrics)

    export_performance(cpu_metrics, gpu_metrics)

    print("\nTüm CSV raporları başarıyla oluşturuldu.")

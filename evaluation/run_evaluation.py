import csv
import json
import time
import statistics

from pathlib import Path
from datetime import datetime
from decimal import Decimal

import psutil

from collections import Counter

from backend.app.services.router_poc import HybridDocumentRouter

import gc
import torch

# Proje dizinleri
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"

DOCUMENTS_DIR = DATASET_DIR / "test_documents"

GROUND_TRUTH_PATH = DATASET_DIR / "ground_truth.json"

RESULTS_DIR = BASE_DIR / "evaluation" / "results"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# Güven skoru eşiği
CONFIDENCE_THRESHOLD = 0.95


# İşlem belleği takibi
process = psutil.Process()


# Hibrit belge yönlendirme motoru
router = HybridDocumentRouter(use_gpu=True)


def load_ground_truth():

    with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as file:
        documents = json.load(file)

    return documents


def validate_dataset(documents):

    errors = []
    document_ids = set()

    for doc in documents:

        document_id = doc["document_id"]

        # Tekrarlanan belge kontrolü
        if document_id in document_ids:
            errors.append(f"Tekrarlanan ID: {document_id}")

        document_ids.add(document_id)

        # Dosya kontrolü
        file_path = DOCUMENTS_DIR / doc["category"] / doc["filename"]

        if not file_path.is_file():
            errors.append(f"Dosya bulunamadı: {file_path}")

        elif file_path.stat().st_size == 0:
            errors.append(f"Dosya boş: {document_id}")

        # Beklenen alanların kontrolü
        if doc["document_type"] == "bank_receipt":
            required_fields = {"invoice_number", "invoice_date", "total_amount"}
        else:
            required_fields = {
                "vendor_tax_id",
                "invoice_number",
                "invoice_date",
                "tax_amount",
                "total_amount",
            }

        missing_fields = required_fields - set(doc.get("expected_fields", {}))

        if missing_fields:
            errors.append(f"{document_id} eksik alanlar: {missing_fields}")

    # Belge sayısı kontrolü
    if len(documents) != 20:
        errors.append(f"Beklenen belge sayısı 20, bulunan: {len(documents)}")

    if errors:
        for error in errors:
            print(f"HATA: {error}")

        raise ValueError("Veri seti doğrulaması başarısız.")

    print("Veri seti doğrulaması başarılı.")

    return True


def print_dataset_summary(documents):

    categories = Counter(doc["category"] for doc in documents)

    routing_methods = Counter(doc["expected_routing"] for doc in documents)

    total_fields = sum(len(doc["expected_fields"]) for doc in documents)

    print("\n--- VERİ SETİ ÖZETİ ---")

    print(f"Toplam belge: {len(documents)}")

    for category, count in categories.items():
        print(f"{category}: {count}")

    print("\n--- BEKLENEN YÖNLENDİRME ---")

    for method, count in routing_methods.items():
        print(f"{method}: {count}")

    print(f"\nToplam referans alanı: {total_fields}")


def analyze_document(doc):

    file_path = DOCUMENTS_DIR / doc["category"] / doc["filename"]

    try:
        # Dosyayı byte olarak oku
        file_bytes = file_path.read_bytes()

        # Zaman ölçümünü başlat
        start_time = time.perf_counter()

        # Hibrit analiz motorunu çalıştır
        routing_path, raw_text, fields, confidence = router.route_and_extract(
            file_bytes=file_bytes, filename=doc["filename"]
        )

        # İşlem süresini hesapla
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

        return {
            "document_id": doc["document_id"],
            "filename": doc["filename"],
            "category": doc["category"],
            "routing_path": routing_path,
            "extracted_fields": fields,
            "confidence_score": confidence,
            "processing_time_ms": elapsed_ms,
            "requires_manual_review": (confidence < CONFIDENCE_THRESHOLD),
            "success": True,
            "error": None,
        }

    except Exception as error:

        return {
            "document_id": doc["document_id"],
            "filename": doc["filename"],
            "category": doc["category"],
            "routing_path": None,
            "extracted_fields": {},
            "confidence_score": None,
            "processing_time_ms": None,
            "requires_manual_review": None,
            "success": False,
            "error": str(error),
        }


def print_memory_usage():

    ram_usage = process.memory_info().rss / (1024**2)

    available_ram = psutil.virtual_memory().available / (1024**2)

    print(f"Python RAM kullanımı: {ram_usage:.2f} MB")
    print(f"Kullanılabilir RAM: {available_ram:.2f} MB")

    if torch.backends.mps.is_available():

        gpu_memory = torch.mps.current_allocated_memory() / (1024**2)

        print(f"MPS tensör belleği: {gpu_memory:.2f} MB")


def clear_memory():

    gc.collect()

    if torch.backends.mps.is_available():
        torch.mps.empty_cache()


def run_evaluation(documents):

    results = []

    print("\n--- BELGE ANALİZLERİ BAŞLADI ---\n")

    for index, doc in enumerate(documents, start=1):

        print(f"[{index}/{len(documents)}] " f"{doc['filename']} analiz ediliyor...")

        result = analyze_document(doc)

        results.append(result)

        # Her belge sonrasında sonuçları kaydet
        save_analysis_results(results)

        # Bellek kullanımını göster
        print_memory_usage()

        # Kullanılmayan belleği temizle
        clear_memory()

        if result["success"]:

            print(
                f"Yöntem: {result['routing_path']} | "
                f"Süre: {result['processing_time_ms']} ms | "
                f"Güven: %{result['confidence_score'] * 100:.2f}"
            )

        else:
            print(f"HATA: {result['error']}")

        print("-" * 60)

    return results


def save_analysis_results(results):

    output_path = RESULTS_DIR / "gpu_results.json"
    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(results, file, ensure_ascii=False, indent=4)

    print(f"\nAnaliz sonuçları kaydedildi: {output_path}")


if __name__ == "__main__":

    documents = load_ground_truth()

    validate_dataset(documents)

    print_dataset_summary(documents)

    results = run_evaluation(documents)
    if router.ocr_engine._reader is not None:
        print("OCR işlem cihazı:", router.ocr_engine._reader.device)

    save_analysis_results(results)

    successful = sum(1 for result in results if result["success"])

    failed = len(results) - successful

    print("\n--- ANALİZ TAMAMLANDI ---")
    print(f"Toplam belge: {len(results)}")
    print(f"Başarıyla işlenen: {successful}")
    print(f"Hata alınan: {failed}")

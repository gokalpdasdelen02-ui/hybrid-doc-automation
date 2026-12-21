import json
from pathlib import Path

import matplotlib.pyplot as plt

# Dosya yolları
BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "evaluation" / "results"

FIGURES_DIR = RESULTS_DIR / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# Renk paleti
NAVY = "#263B50"
TEAL = "#087F78"
ORANGE = "#D98C32"
GRAY = "#64748B"


# Genel grafik ayarları
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def load_metrics(filename):

    with open(RESULTS_DIR / filename, "r", encoding="utf-8") as file:

        return json.load(file)


def save_chart(fig, filename):

    fig.tight_layout()

    fig.savefig(FIGURES_DIR / filename, dpi=300, bbox_inches="tight")

    plt.close(fig)

    print(f"Grafik oluşturuldu: {filename}")


def plot_performance(cpu, gpu):

    labels = ["İlk OCR işlemi", "Genel ortalama", "İlk işlem hariç\nortalama", "Medyan"]

    keys = ["ocr_first_ms", "ocr_average_ms", "ocr_warm_average_ms", "ocr_median_ms"]

    cpu_values = [cpu["performance"][key] / 1000 for key in keys]

    gpu_values = [gpu["performance"][key] / 1000 for key in keys]

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    cpu_bars = ax.bar(
        [i - width / 2 for i in x], cpu_values, width, label="CPU", color=NAVY
    )

    gpu_bars = ax.bar(
        [i + width / 2 for i in x],
        gpu_values,
        width,
        label="GPU (Apple MPS)",
        color=TEAL,
    )

    for bars in [cpu_bars, gpu_bars]:

        ax.bar_label(
            bars,
            labels=[f"{bar.get_height():.2f}".replace(".", ",") for bar in bars],
            padding=4,
        )

    ax.set_title("CPU ve GPU OCR İşlem Sürelerinin Karşılaştırılması", pad=20)

    ax.set_ylabel("İşlem süresi (saniye)")

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)

    ax.set_ylim(0, max(cpu_values + gpu_values) * 1.2)

    ax.legend(frameon=False)

    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    save_chart(fig, "01_cpu_gpu_performance.png")


def plot_field_accuracy(metrics):

    field_labels = {
        "vendor_tax_id": "Satıcı VKN",
        "invoice_number": "Fatura Numarası",
        "invoice_date": "Fatura Tarihi",
        "tax_amount": "KDV Tutarı",
        "total_amount": "Genel Toplam",
    }

    labels = list(field_labels.values())

    values = [metrics["field_accuracy"][key]["accuracy"] for key in field_labels]

    colors = [TEAL if value >= 95 else ORANGE for value in values]

    fig, ax = plt.subplots(figsize=(10, 5))

    bars = ax.barh(labels, values, color=colors, height=0.55)

    ax.bar_label(
        bars, labels=[f"%{value:.2f}".replace(".", ",") for value in values], padding=6
    )

    ax.axvline(
        95, color=NAVY, linestyle="--", linewidth=1.5, label="%95 hedef doğruluk"
    )

    ax.set_title("Finansal Alan Bazlı Çıkarım Doğruluğu", pad=20)

    ax.set_xlabel("Doğruluk (%)")

    ax.set_xlim(0, 115)
    ax.set_xticks(range(0, 101, 20))

    ax.invert_yaxis()

    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)

    save_chart(fig, "02_field_accuracy.png")


def plot_category_accuracy(metrics):

    category_labels = {
        "digital_pdf": "Dijital PDF",
        "scanned_pdf": "Taranmış PDF",
        "images": "PNG / JPEG",
        "receipts": "Banka\nDekontu",
        "invalid": "Eksik / Hatalı\nFatura",
    }

    labels = list(category_labels.values())

    values = [metrics["category_accuracy"][key]["accuracy"] for key in category_labels]

    fig, ax = plt.subplots(figsize=(10, 6))

    bars = ax.bar(labels, values, color=[NAVY, TEAL, TEAL, ORANGE, GRAY], width=0.6)

    ax.bar_label(
        bars, labels=[f"%{value:.2f}".replace(".", ",") for value in values], padding=5
    )

    ax.set_title("Belge Türüne Göre Alan Kontrol Başarısı", pad=20)

    ax.set_ylabel("Başarı oranı (%)")

    ax.set_ylim(0, 115)
    ax.set_yticks(range(0, 101, 20))

    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    save_chart(fig, "03_category_accuracy.png")


def plot_approval_distribution(metrics):

    automatic = metrics["automatic_approval"]
    manual = metrics["manual_review"]

    values = [automatic, manual]

    labels = [f"Otomatik Onay ({automatic})", f"Manuel Onay Bekliyor ({manual})"]

    fig, ax = plt.subplots(figsize=(8, 6))

    wedges, _, _ = ax.pie(
        values,
        colors=[TEAL, ORANGE],
        startangle=90,
        autopct=lambda p: f"%{p:.0f}",
        pctdistance=0.81,
        textprops={"color": "white", "fontsize": 13, "fontweight": "bold"},
        wedgeprops={"width": 0.38, "edgecolor": "white", "linewidth": 3},
    )

    ax.text(
        0,
        0,
        f"{sum(values)}\nBelge",
        ha="center",
        va="center",
        fontsize=20,
        fontweight="bold",
        color=NAVY,
    )

    ax.set_title("Belge Onay Durumlarının Dağılımı", pad=20)

    ax.legend(
        wedges,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.02),
        frameon=False,
        ncol=2,
    )

    save_chart(fig, "04_approval_distribution.png")


if __name__ == "__main__":

    cpu_metrics = load_metrics("cpu_metrics.json")
    gpu_metrics = load_metrics("gpu_metrics.json")

    plot_performance(cpu_metrics, gpu_metrics)

    plot_field_accuracy(cpu_metrics)

    plot_category_accuracy(cpu_metrics)

    plot_approval_distribution(cpu_metrics)

    print("\nTüm grafikler başarıyla oluşturuldu.")

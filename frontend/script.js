if (window.lucide) {
    lucide.createIcons();
}

// Dosya yükleme elemanları

const fileInput = document.getElementById("fileInput");
const dropZone = document.getElementById("dropZone");
const fileInfo = document.getElementById("fileInfo");
const fileName = document.getElementById("fileName");
const fileSize = document.getElementById("fileSize");
const removeFile = document.getElementById("removeFile");

// Analiz ekranı elemanları

const emptyState = document.getElementById("emptyState");
const loadingState = document.getElementById("loadingState");
const analysisResult = document.getElementById("analysisResult");
const resultDiv = document.getElementById("result");
const uploadBtn = document.getElementById("uploadBtn");

// Güven skoru ve onay durumu

const statusBadge = document.getElementById("statusBadge");
const confidenceValue = document.getElementById("confidenceValue");
const confidenceFill = document.getElementById("confidenceFill");

// Fatura bilgileri

const vendorTaxId = document.getElementById("vendorTaxId");
const invoiceNumber = document.getElementById("invoiceNumber");
const invoiceDate = document.getElementById("invoiceDate");
const taxAmount = document.getElementById("taxAmount");
const totalAmount = document.getElementById("totalAmount");

// İşlem bilgileri

const routingPath = document.getElementById("routingPath");
const processingTime = document.getElementById("processingTime");

// Son belgeler tablosu

const recentDocumentsBody = document.getElementById("recentDocumentsBody");
const documentsMessage = document.getElementById("documentsMessage");

// Analiz ekranının durumunu yönetir

function setScreenState(state) {

    emptyState.hidden = state !== "empty";

    loadingState.hidden = state !== "loading";

    analysisResult.hidden = state !== "success";

    statusBadge.hidden = state !== "success";

    resultDiv.classList.toggle("hidden", state !== "error");

    uploadBtn.disabled = state === "loading";

}

function formatCurrency(value) {
    if (value === null || value === undefined) {
        return "Bulunamadı";
    }

    const formattedValue = new Intl.NumberFormat("tr-TR", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(value);

    return `${formattedValue} ₺`;
}

function formatDate(value) {
    if (!value) {
        return "Bulunamadı";
    }

    const parts = value.split(/[./-]/);

    if (parts.length !== 3) {
        return "Geçersiz tarih";
    }

    if (parts[0].length === 4) {
        return `${parts[2]}.${parts[1]}.${parts[0]}`;
    }

    return parts.join(".");
}

function displayAnalysisResult(data) {
    const extractedData = data.extracted_data ?? {};

    // 1. Onay durumu
    if (data.requires_manual_review) {
        statusBadge.textContent = "Manuel Onay Bekliyor";
        statusBadge.className = "status-badge status-pending";
    } else {
        statusBadge.textContent = "Otomatik Onay";
        statusBadge.className = "status-badge status-approved";
    }

    // 2. Güven skoru
    const confidence = data.confidence_score * 100;

    confidenceValue.textContent = `%${confidence.toLocaleString("tr-TR", {
        maximumFractionDigits: 2
    })}`;

    confidenceFill.style.width = `${confidence}%`;
    confidenceFill.style.backgroundColor =
    data.requires_manual_review ? "#d97706" : "#198754";

    // 3. Fatura bilgileri
    vendorTaxId.textContent =
        extractedData.vendor_tax_id ?? "Bulunamadı";

    invoiceNumber.textContent =
        extractedData.invoice_number ?? "Bulunamadı";

    invoiceDate.textContent =
        formatDate(extractedData.invoice_date);

    taxAmount.textContent =
        formatCurrency(extractedData.tax_amount);

    totalAmount.textContent =
        formatCurrency(extractedData.total_amount);

    // 4. İşleme yöntemi
    const routingLabels = {
        DIGITAL_PDF: "Dijital PDF",
        OCR_PIPELINE: "OCR (Optik Karakter Tanıma)"
    };

    routingPath.textContent =
        routingLabels[data.routing_path] ?? "Bilinmiyor";

    // 5. İşlem süresi
    processingTime.textContent =
        `${data.processing_time_ms.toLocaleString("tr-TR", {
            maximumFractionDigits: 2
        })} ms`;

    // 6. Sonuç panelini göster
    setScreenState("success");
}

async function loadRecentDocuments() {

    documentsMessage.hidden = false;
    documentsMessage.classList.remove("error");
    documentsMessage.textContent = "Belgeler yükleniyor...";

    recentDocumentsBody.replaceChildren();

    try {
        const response = await fetch(
            "http://localhost:8000/api/v1/documents/recent"
        );

        if (!response.ok) {
            throw new Error("Belgeler alınamadı.");
        }

        const documents = await response.json();

        // Kayıt yoksa
        if (documents.length === 0) {
            documentsMessage.textContent =
                "Henüz analiz edilmiş bir belge bulunmuyor.";
            return;
        }

        // Her belge için bir satır oluştur
        documents.forEach(function (doc) {

            const row = document.createElement("tr");

            // Dosya adı
            const nameCell = row.insertCell();

            const nameContainer = document.createElement("div");
            nameContainer.className = "document-name";

            const icon = document.createElement("i");
            icon.setAttribute("data-lucide", "file-text");

            const name = document.createElement("span");
            name.textContent = doc.filename;

            nameContainer.append(icon, name);
            nameCell.appendChild(nameContainer);

            // Fatura tarihi
            const dateCell = row.insertCell();
            dateCell.textContent = formatDate(doc.invoice_date);

            // Toplam tutar
            const amountCell = row.insertCell();
            amountCell.textContent = formatCurrency(doc.total_amount);

            // Güven skoru
            const confidenceCell = row.insertCell();

            confidenceCell.textContent =
                `%${(doc.confidence_score * 100).toLocaleString("tr-TR", {
                    maximumFractionDigits: 2
                })}`;

            // Onay durumu
            const statusCell = row.insertCell();
            const badge = document.createElement("span");

            if (doc.status === "OTOMATIK_ONAY") {
                badge.className = "document-status approved";
                badge.textContent = "Otomatik Onay";
            } else if (doc.status === "MANUEL_ONAY_BEKLIYOR") {
                badge.className = "document-status pending";
                badge.textContent = "Manuel Onay Bekliyor";
            } else {
                badge.className = "document-status";
                badge.textContent = "Bilinmiyor";
            }

            statusCell.appendChild(badge);

            // Satırı tabloya ekle
            recentDocumentsBody.appendChild(row);
        });

        documentsMessage.hidden = true;

        // Dinamik oluşturulan ikonları yükle
        if (window.lucide) {
            lucide.createIcons();
        }

    } catch (error) {
        console.error("Belge listeleme hatası:", error);

        documentsMessage.hidden = false;
        documentsMessage.classList.add("error");
        documentsMessage.textContent =
            "Belgeler yüklenirken bir hata oluştu.";
    }
}

// Dosya seçildiğinde bilgilerini göster

fileInput.addEventListener("change", function () {

    setScreenState("empty");

    const file = fileInput.files[0];

    if (!file) {
        fileInfo.hidden = true;
        return;
    }

    fileName.textContent = file.name;

    fileSize.textContent =
        (file.size / 1024).toFixed(2) + " KB";

    fileInfo.hidden = false;

});

// Seçilen dosyayı kaldır

removeFile.addEventListener("click", function () {

    setScreenState("empty");

    fileInput.value = "";

    fileInfo.hidden = true;

    fileName.textContent = "";

    fileSize.textContent = "";

});

// Dosya alanın üzerine sürüklendiğinde

dropZone.addEventListener("dragover", function () {

    dropZone.classList.add("drag-over");

});

// Dosya alandan çıkarıldığında

dropZone.addEventListener("dragleave", function () {

    dropZone.classList.remove("drag-over");

});

// Dosya bırakıldığında

dropZone.addEventListener("drop", function () {

    dropZone.classList.remove("drag-over");

});

uploadBtn.addEventListener("click", async () => {

    // 1. Dosya seçilmiş mi?
    if (fileInput.files.length === 0) {
        resultDiv.textContent = "Lütfen önce bir belge seçin.";
        setScreenState("error");
        return;
    }

    // 2. Gönderilecek dosyayı hazırla
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    // 3. Yükleniyor ekranını göster
    setScreenState("loading");

    fileInput.disabled = true;
    removeFile.disabled = true;

    try {
        // 4. Dosyayı backend'e gönder
        const response = await fetch(
            "http://localhost:8000/api/v1/documents/analyze",
            {
                method: "POST",
                body: formData
            }
        );

        // 5. Backend hata döndürdü mü?
        if (!response.ok) {
            resultDiv.textContent =
                `Belge analiz edilemedi. Hata kodu: ${response.status}`;

            setScreenState("error");
            return;
        }

        // 6. JSON yanıtını al
        const data = await response.json();

        // 7. Analiz sonuçlarını ekrana yerleştir
        displayAnalysisResult(data);

        // 8. Son belgeler tablosunu güncelle
        loadRecentDocuments();

    } catch (error) {
        console.error("Analiz hatası:", error);

        resultDiv.textContent =
            "Analiz tamamlanamadı. Sunucu bağlantısını kontrol edin.";

        setScreenState("error");

    } finally {
        // 8. Dosya işlemlerini tekrar aktif hale getir
        fileInput.disabled = false;
        removeFile.disabled = false;
        uploadBtn.disabled = false;
    }
});

// Sayfa açıldığında son belgeleri getir
loadRecentDocuments();
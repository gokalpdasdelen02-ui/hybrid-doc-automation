# Yapay Zekâ Destekli Hibrit Belge Ayrıştırma ve Muhasebe Otomasyon Sistemi

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![EasyOCR](https://img.shields.io/badge/EasyOCR-OCR-orange)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)

**İstanbul Beykent Üniversitesi**<br>
**Bilgisayar Mühendisliği Bölümü**<br>
**Tasarım Projesi – Güz Dönemi**

Finansal belgelerden yapılandırılmış veri çıkarımı gerçekleştiren, belge içeriğine göre uygun işleme yöntemini otomatik olarak belirleyen ve güven skoruna dayalı insan onayı mekanizmasını destekleyen web tabanlı bir muhasebe otomasyon prototipidir.

---

## İçindekiler

- [Projenin Amacı](#projenin-amacı)
- [Mühendislik Problemi](#mühendislik-problemi)
- [Geliştirilen Özellikler](#geliştirilen-özellikler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Kullanılan Teknolojiler](#kullanılan-teknolojiler)
- [Proje Dizin Yapısı](#proje-dizin-yapısı)
- [Kurulum ve Çalıştırma](#kurulum-ve-çalıştırma)
- [API Servisleri](#api-servisleri)
- [Test Veri Seti](#test-veri-seti)
- [Deneysel Sonuçlar](#deneysel-sonuçlar)
- [Testlerin Çalıştırılması](#testlerin-çalıştırılması)
- [Mevcut Kısıtlar](#mevcut-kısıtlar)
- [Geliştirme Yol Haritası](#geliştirme-yol-haritası)

---

## Projenin Amacı

Projenin temel amacı, finansal belgelerin manuel olarak incelenmesi ve muhasebe sistemlerine aktarılması sırasında oluşabilecek zaman kayıplarını ve veri giriş hatalarını azaltmaktır.

Bu kapsamda dijital PDF belgelerinin doğrudan metin çıkarımıyla, taranmış belgelerin ve görüntülerin ise optik karakter tanıma (OCR) yöntemleriyle işlenmesini sağlayan hibrit bir mimari geliştirilmiştir.

Projenin uzun vadeli hedefleri şunlardır.

- Finansal belgelerden otomatik veri çıkarımı gerçekleştirmek.
- Gereksiz OCR işlemlerini azaltarak işlem süresini iyileştirmek.
- Düşük donanım kaynaklarına sahip bilgisayarlarda çalışabilmek.
- Düşük güven skoruna sahip belgeleri insan kontrolüne yönlendirmek.
- Yapılandırılmış verilerin muhasebe sistemlerine aktarılmasını sağlamak.

---

## Mühendislik Problemi

Farklı belge biçimleri, değişken fatura tasarımları, görüntü kalitesi ve sınırlı donanım kaynakları finansal belge ayrıştırma işlemlerini zorlaştırmaktadır.

Her belgeye OCR uygulanması, dijital metin içeren belgelerde gereksiz işlem yükü oluşturmaktadır.

Bu problemi çözmek amacıyla PDF metin katmanını analiz eden ve uygun veri çıkarım yöntemini otomatik olarak belirleyen hibrit bir belge yönlendirme mekanizması geliştirilmiştir.

### Performans ve doğruluk hedefleri

| Hedef                                      | Hedeflenen Değer |
| ------------------------------------------ | ---------------: |
| Dijital PDF işlem süresi                   |         ≤ 100 ms |
| 1080p görüntü OCR işlem süresi             |     ≤ 1,5 saniye |
| Temel fatura alanlarının çıkarım doğruluğu |            ≥ %95 |
| Otomatik onay için minimum güven skoru     |              %95 |

Bu hedeflere ulaşılması için geliştirme ve optimizasyon çalışmaları devam etmektedir.

---

## Geliştirilen Özellikler

### Belge işleme

- PDF, PNG ve JPEG dosya desteği
- Dijital PDF ve taranmış PDF ayrımı
- Otomatik belge yönlendirme
- PyMuPDF ile doğrudan metin çıkarımı
- EasyOCR ile Türkçe ve İngilizce karakter tanıma
- CPU ve GPU destekli OCR çalıştırma
- Düzenli ifadeler (Regex) ile finansal alan çıkarımı

### Finansal veri çıkarımı

| Alan                         | Veri Anahtarı    |
| ---------------------------- | ---------------- |
| Satıcı Vergi Kimlik Numarası | `vendor_tax_id`  |
| Fatura Numarası              | `invoice_number` |
| Fatura Tarihi                | `invoice_date`   |
| KDV Tutarı                   | `tax_amount`     |
| Genel Toplam                 | `total_amount`   |

### Doğrulama ve kayıt

- Tarih geçerlilik kontrolü
- Farklı parasal sayı biçimlerinin işlenmesi
- Eksik alan kontrolü
- Belge güven skoru hesaplama
- Otomatik onay durumunun belirlenmesi
- Manuel inceleme gerektiren belgelerin işaretlenmesi
- Analiz sonuçlarının SQLite veritabanına kaydedilmesi

### Web arayüzü

- Sürükle ve bırak ile belge yükleme
- Dosya türü kontrolü
- Analiz sırasında yükleniyor animasyonu
- Dinamik analiz sonuç paneli
- Görsel güven skoru çubuğu
- Belge onay durumu göstergesi
- Son analiz edilen belgelerin listelenmesi
- Analiz sonrasında belge listesinin otomatik güncellenmesi

---

## Sistem Mimarisi

```mermaid
flowchart TD
    A[Belge Yükleme] --> B[FastAPI]
    B --> C[Hibrit Belge Yönlendirici]

    C --> D{Yeterli PDF metni var mı?}

    D -->|Evet| E[PyMuPDF]
    D -->|Hayır| F[EasyOCR]

    E --> G[Finansal Alan Çıkarımı]
    F --> G

    G --> H[Veri Doğrulama]
    H --> I[Güven Skoru Hesaplama]

    I --> J{Güven skoru en az %95 mi?}

    J -->|Evet| K[Otomatik Onay]
    J -->|Hayır| L[Manuel Onay Bekliyor]

    K --> M[(SQLite)]
    L --> M

    M --> N[Analiz Sonuç Paneli]
```

### Hibrit belge yönlendirme

Sistem, PDF belgelerinden çıkarılabilen metnin uzunluğunu kontrol ederek uygulanacak işleme yöntemini belirler.

| Koşul                            | İşleme Yöntemi |
| -------------------------------- | -------------- |
| PDF metin uzunluğu ≥ 40 karakter | `DIGITAL_PDF`  |
| PDF metin uzunluğu < 40 karakter | `OCR_PIPELINE` |
| PNG veya JPEG görüntü            | `OCR_PIPELINE` |

Taranmış PDF belgelerinin ilk sayfası 200 DPI çözünürlükte görüntüye dönüştürülerek OCR motoruna aktarılır.

### Güven skoru mekanizması

Belge güven skoru, metin çıkarım yönteminin başlangıç güven değeri ve bulunan finansal alanların oranı kullanılarak hesaplanmaktadır.

```text
Alan Doluluk Oranı = Bulunan Alan Sayısı / 5

Güven Skoru = Başlangıç Güveni × (0,5 + 0,5 × Alan Doluluk Oranı)
```

| Güven Skoru | Sistem Kararı        |
| ----------- | -------------------- |
| ≥ %95       | Otomatik Onay        |
| < %95       | Manuel Onay Bekliyor |

Güven skoru, belgenin inceleme gereksinimini belirlemek için kullanılan bir ölçüttür. Gerçek veri çıkarım doğruluğu ayrıca referans verilerle karşılaştırılarak ölçülmektedir.

---

## Kullanılan Teknolojiler

| Katman                  | Teknolojiler                          |
| ----------------------- | ------------------------------------- |
| Programlama dili        | Python 3.12                           |
| Backend                 | FastAPI, Uvicorn                      |
| Frontend                | HTML5, CSS3, JavaScript               |
| Arayüz tasarımı         | Tailwind CSS, Lucide Icons            |
| PDF işleme              | PyMuPDF                               |
| OCR                     | EasyOCR                               |
| Derin öğrenme altyapısı | PyTorch                               |
| GPU hızlandırma         | Apple Metal Performance Shaders (MPS) |
| Finansal alan çıkarımı  | Regex                                 |
| Veritabanı              | SQLite                                |
| ORM                     | SQLAlchemy                            |
| Veri modelleri          | Pydantic                              |
| Test                    | Pytest                                |
| Sentetik veri üretimi   | ReportLab, Pillow                     |
| Performans izleme       | psutil                                |
| Veri görselleştirme     | Matplotlib                            |
| Sürüm kontrolü          | Git, GitHub                           |

---

## Proje Dizin Yapısı

```text
hybrid-doc-automation/
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   ├── ocr_engine.py
│   │   │   ├── pdf_parser.py
│   │   │   └── router_poc.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── tests/
│   │   └── test_pdf_parser.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── dataset/
│   ├── test_documents/
│   │   ├── digital_pdf/
│   │   ├── scanned_pdf/
│   │   ├── images/
│   │   ├── receipts/
│   │   └── invalid/
│   ├── generate_dataset.py
│   ├── ground_truth.json
│   └── requirements.txt
├── evaluation/
│   ├── results/
│   │   └── figures/
│   ├── run_evaluation.py
│   ├── compare_results.py
│   ├── export_results.py
│   ├── generate_charts.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

---

## Kurulum ve Çalıştırma

### 1. Projenin klonlanması

```bash
git clone https://github.com/gokalpdasdelen02-ui/hybrid-doc-automation.git
cd hybrid-doc-automation
```

### 2. Sanal ortam oluşturulması

```bash
python3 -m venv backend/venv
```

macOS ve Linux için

```bash
source backend/venv/bin/activate
```

Windows PowerShell için

```powershell
.\backend\venv\Scripts\Activate.ps1
```

### 3. Backend bağımlılıklarının yüklenmesi

```bash
python -m pip install -r backend/requirements.txt
```

### 4. Backend servisinin başlatılması

```bash
cd backend
python -m uvicorn app.main:app --reload
```

- API adresi → http://127.0.0.1:8000
- Swagger UI → http://127.0.0.1:8000/docs
- Sağlık kontrolü → http://127.0.0.1:8000/health

EasyOCR ilk kullanımda gerekli model dosyalarını indirebilir. Bu nedenle ilk OCR işleminde internet bağlantısı gerekebilir.

### 5. Frontend arayüzünün başlatılması

Yeni bir terminalde proje ana dizininden aşağıdaki komut çalıştırılabilir.

```bash
python3 -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Arayüze tarayıcı üzerinden erişilebilir.

http://127.0.0.1:5500

Alternatif olarak Visual Studio Code Live Server eklentisi kullanılabilir.

Arayüzde kullanılan CDN kaynakları için internet bağlantısı gerekmektedir.

---

## API Servisleri

| HTTP Metodu | Endpoint                    | Açıklama                       |
| ----------- | --------------------------- | ------------------------------ |
| GET         | `/health`                   | Servis durumunu kontrol eder.  |
| POST        | `/api/v1/documents/analyze` | Yüklenen belgeyi analiz eder.  |
| GET         | `/api/v1/documents/recent`  | Son beş belge kaydını getirir. |

### Örnek analiz isteği

Proje ana dizininden örnek bir test belgesi gönderilebilir.

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/documents/analyze \
  -F "file=@dataset/test_documents/digital_pdf/F01_invoice.pdf"
```

API yanıtı belge kimliği, dosya adı, işleme yöntemi, işlem süresi, güven skoru, onay durumu ve çıkarılan finansal alanları içermektedir.

---

## Test Veri Seti

Sistemin farklı belge biçimlerindeki davranışını ölçebilmek amacıyla 20 sentetik test belgesi oluşturulmuştur.

| Belge Türü            | Belge Sayısı | Belge Kimlikleri |
| --------------------- | -----------: | ---------------- |
| Dijital PDF fatura    |            8 | F01–F08          |
| Taranmış PDF fatura   |            4 | F09–F12          |
| PNG / JPEG fatura     |            4 | F13–F16          |
| Banka dekontu         |            2 | F17–F18          |
| Eksik / hatalı fatura |            2 | F19–F20          |
| **Toplam**            |       **20** |                  |

Taranmış PDF ve görüntü faturaları, dijital faturaların farklı biçimlere dönüştürülmesiyle elde edilmiştir. Böylece aynı fatura içeriğinin farklı işleme yöntemlerindeki sonuçları karşılaştırılabilmektedir.

Her belge için beklenen finansal alanlar ve işleme yöntemleri referans veri dosyasında tanımlanmıştır.

- [Referans veri dosyası](dataset/ground_truth.json)
- [Veri seti oluşturma kodu](dataset/generate_dataset.py)
- [Test belgeleri](dataset/test_documents/)

Toplam 96 referans alan kontrolü gerçekleştirilmektedir.

---

## Deneysel Sonuçlar

### Test ortamı

| Bileşen                | Özellik     |
| ---------------------- | ----------- |
| Bilgisayar             | MacBook Air |
| İşlemci                | Apple M2    |
| Bellek                 | 8 GB        |
| İşletim sistemi        | macOS       |
| GPU altyapısı          | Apple MPS   |
| Python                 | 3.12        |
| Test belgesi sayısı    | 20          |
| Referans alan kontrolü | 96          |

### Genel başarı sonuçları

| Performans Metriği             |    CPU | GPU (MPS) |
| ------------------------------ | -----: | --------: |
| Başarıyla işlenen belge        |  20/20 |     20/20 |
| Doğru yönlendirilen belge      |  20/20 |     20/20 |
| Yönlendirme doğruluğu          |   %100 |      %100 |
| Doğru alan kontrolü            |  83/96 |     83/96 |
| Genel alan kontrol başarısı    | %86,46 |    %86,46 |
| Standart fatura alan doğruluğu | %88,75 |    %88,75 |
| Otomatik onay                  |      5 |         5 |
| Manuel onay bekleyen           |     15 |        15 |

### 1. CPU ve GPU performans karşılaştırması

OCR gerektiren sekiz belge üzerinde CPU ve Apple MPS destekli GPU deneyleri gerçekleştirilmiştir.

| Performans Metriği       |      CPU | GPU (MPS) |
| ------------------------ | -------: | --------: |
| İlk OCR işlemi           | 24,87 sn |  10,48 sn |
| Ortalama OCR süresi      | 14,95 sn |   4,71 sn |
| İlk işlem hariç ortalama | 13,53 sn |   3,88 sn |
| Medyan OCR süresi        | 13,59 sn |   3,93 sn |

![CPU ve GPU performans karşılaştırması](evaluation/results/figures/01_cpu_gpu_performance.png)

GPU hızlandırmasıyla ortalama OCR işlem süresinde yaklaşık **%68,52 azalma** ve **3,18 kat hızlanma** gözlemlenmiştir.

Her iki deneyde de aynı finansal alan doğruluk sonuçları elde edilmiştir.

Ölçümler belge yönlendirme ve veri çıkarım işlemlerini kapsamaktadır. HTTP iletişimi, dosya yükleme ve veritabanına kayıt süreleri ölçümlere dahil edilmemiştir.

### 2. Finansal alan bazlı doğruluk

16 standart fatura belgesi üzerinde beş temel finansal alan değerlendirilmiştir.

| Finansal Alan   | Doğru / Toplam |   Doğruluk |
| --------------- | -------------: | ---------: |
| Satıcı VKN      |          10/16 |     %62,50 |
| Fatura Numarası |          13/16 |     %81,25 |
| Fatura Tarihi   |          16/16 |       %100 |
| KDV Tutarı      |          16/16 |       %100 |
| Genel Toplam    |          16/16 |       %100 |
| **Genel**       |      **71/80** | **%88,75** |

![Finansal alan doğruluğu](evaluation/results/figures/02_field_accuracy.png)

Fatura tarihi, KDV tutarı ve genel toplam alanlarında test veri seti üzerinde tam doğruluk elde edilmiştir.

Satıcı VKN ve fatura numarası alanlarında farklı belge şablonları ve OCR kaynaklı karakter tanıma hataları nedeniyle iyileştirme gereksinimi bulunmaktadır.

### 3. Belge türüne göre başarı

| Belge Türü            | Doğru Kontrol | Başarı Oranı |
| --------------------- | ------------: | -----------: |
| Dijital PDF           |         37/40 |       %92,50 |
| Taranmış PDF          |         18/20 |       %90,00 |
| PNG / JPEG            |         16/20 |       %80,00 |
| Banka dekontu         |           2/6 |       %33,33 |
| Eksik / hatalı fatura |         10/10 |      %100,00 |

![Belge türüne göre başarı](evaluation/results/figures/03_category_accuracy.png)

Eksik veya hatalı faturaların değerlendirilmesinde, bulunmaması beklenen alanların boş döndürülmesi de başarılı kontrol olarak kabul edilmiştir.

Banka dekontlarında işlem numarası ve işlem tutarının çıkarılmasına yönelik kuralların geliştirilmesi planlanmaktadır.

### 4. Belge onay durumlarının dağılımı

| Onay Durumu          | Belge Sayısı |     Oran |
| -------------------- | -----------: | -------: |
| Otomatik Onay        |            5 |      %25 |
| Manuel Onay Bekliyor |           15 |      %75 |
| **Toplam**           |       **20** | **%100** |

<p align="center">
  <img src="evaluation/results/figures/04_approval_distribution.png" width="500" alt="Belge onay durumları">
</p>

Uygulanan güven skoru eşiği sonucunda beş belge otomatik olarak onaylanmış, on beş belge manuel inceleme gerektiren belge olarak işaretlenmiştir.

### 5. Deney sonuçlarının değerlendirilmesi

Güz dönemi kapsamında gerçekleştirilen deneylerde hibrit belge yönlendirme mekanizması test veri setindeki tüm belgeler için beklenen işleme yöntemini seçmiştir.

GPU hızlandırması OCR işlem sürelerini önemli ölçüde azaltmıştır. Bununla birlikte OCR performansı ve finansal alan çıkarım doğruluğu için belirlenen nihai hedeflere henüz ulaşılamamıştır.

Deneyler sınırlı sayıda sentetik belge ve her donanım yapılandırması için bir tamamlanmış çalışma üzerinden gerçekleştirilmiştir. Sonuçların gerçek kullanım koşullarına genellenebilmesi için daha geniş veri setleri ve tekrarlı performans deneyleri gerekmektedir.

### Deney sonuç dosyaları

- [Belge bazlı sonuçlar (CSV)](evaluation/results/document_results.csv)
- [Finansal alan doğrulukları (CSV)](evaluation/results/field_accuracy.csv)
- [Performans karşılaştırması (CSV)](evaluation/results/performance_summary.csv)
- [CPU metrikleri (JSON)](evaluation/results/cpu_metrics.json)
- [GPU metrikleri (JSON)](evaluation/results/gpu_metrics.json)

---

## Testlerin Çalıştırılması

Aşağıdaki komutlar proje ana dizininden, ilgili sanal ortam etkinleştirilerek çalıştırılmalıdır.

### Birim testleri

```bash
python -m pytest backend/tests/test_pdf_parser.py -q
```

### Sentetik veri setinin oluşturulması

Veri üretimi için ayrı bir sanal ortam kullanılabilir.

```bash
python3 -m venv dataset/venv
source dataset/venv/bin/activate
python -m pip install -r dataset/requirements.txt
python dataset/generate_dataset.py
deactivate
```

Veri üretim betiğinde macOS Arial yazı tipi yolları kullanılmaktadır. Farklı işletim sistemlerinde yazı tipi yollarının güncellenmesi gerekebilir.

### Değerlendirme bağımlılıkları

```bash
source backend/venv/bin/activate
python -m pip install -r evaluation/requirements.txt
```

### Belge analizlerinin gerçekleştirilmesi

```bash
python -m evaluation.run_evaluation
```

CPU ve GPU deneyleri için `evaluation/run_evaluation.py` dosyasındaki `use_gpu` parametresi ve sonuç dosyası adı birlikte yapılandırılmalıdır.

| Deney | use_gpu | Sonuç Dosyası      |
| ----- | ------- | ------------------ |
| CPU   | `False` | `cpu_results.json` |
| GPU   | `True`  | `gpu_results.json` |

GPU deneyi için uyumlu donanım ve PyTorch desteği gerekmektedir.

### Referans verilerle karşılaştırma

```bash
python -m evaluation.compare_results
```

### CSV dosyalarının oluşturulması

```bash
python -m evaluation.export_results
```

### Grafiklerin oluşturulması

```bash
python -m evaluation.generate_charts
```

Oluşturulan sonuçlar `evaluation/results/` dizinine kaydedilmektedir.

---

## Mevcut Kısıtlar

- Test veri seti sınırlı sayıda sentetik belgeden oluşmaktadır.
- Taranmış PDF belgelerinde yalnızca ilk sayfa OCR işlemine alınmaktadır.
- Bazı fatura tasarımlarında VKN ve fatura numarası çıkarımında hatalar oluşabilmektedir.
- Banka dekontlarına özgü veri çıkarım kuralları sınırlıdır.
- Manuel onay durumları belirlenebilmekte, kullanıcı tarafından veri düzeltme işlemleri henüz gerçekleştirilememektedir.
- OCR işlem süresi hedeflenen seviyenin üzerindedir.
- Muhasebe yazılımlarıyla doğrudan entegrasyon henüz tamamlanmamıştır.

Uygulama akademik amaçlı bir kavram kanıtlama (Proof of Concept) çalışmasıdır. Analiz edilen belgelerin ham metinleri yerel veritabanında saklandığından geliştirme ortamında sentetik veya anonimleştirilmiş belgelerin kullanılması önerilmektedir.

---

## Geliştirme Yol Haritası

### Güz dönemi – Tamamlanan çalışmalar

- [x] Sistem gereksinimlerinin belirlenmesi
- [x] Hibrit belge işleme mimarisinin tasarlanması
- [x] FastAPI tabanlı backend geliştirilmesi
- [x] Dijital PDF metin çıkarımı
- [x] OCR entegrasyonu
- [x] Regex tabanlı finansal alan çıkarımı
- [x] Güven skoru hesaplama mekanizması
- [x] SQLite veritabanı entegrasyonu
- [x] Belge yükleme arayüzü
- [x] Analiz sonuç paneli
- [x] Son belgelerin listelenmesi
- [x] Birim testlerinin hazırlanması
- [x] Sentetik test veri setinin oluşturulması
- [x] Otomatik doğruluk değerlendirme altyapısı
- [x] CPU ve GPU performans karşılaştırması
- [x] Deney sonuçlarının CSV ve grafik olarak raporlanması

### Bahar dönemi – Planlanan çalışmalar

- [ ] OpenCV ile görüntü ön işleme
- [ ] OCR performans optimizasyonu
- [ ] Finansal alan çıkarım doğruluğunun artırılması
- [ ] Banka dekontu ve irsaliye desteğinin geliştirilmesi
- [ ] Çok sayfalı taranmış PDF desteği
- [ ] Manuel veri düzeltme ve onay ekranı
- [ ] Human-in-the-Loop iş akışının tamamlanması
- [ ] PostgreSQL entegrasyonu
- [ ] Muhasebe sistemleriyle veri aktarımı
- [ ] Daha geniş ve çeşitli test veri setleri
- [ ] Yük ve kaynak tüketimi testleri
- [ ] Uçtan uca sistem performansının değerlendirilmesi

---

## Proje Durumu

**Güz dönemi prototip geliştirme ve deneysel değerlendirme çalışmaları tamamlanmıştır.**

Bahar döneminde sistemin doğruluk, performans, kullanıcı etkileşimi ve muhasebe entegrasyonu açısından geliştirilmesi planlanmaktadır.

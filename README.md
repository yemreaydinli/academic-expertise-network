# Akademik Uzmanlık Ağı — Graf Modelleme ve Analiz Sistemi

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![NetworkX](https://img.shields.io/badge/Graf%20Analizi-%C3%96zel%20Graf%20%2B%20NetworkX-0ea5e9)
![OpenAlex](https://img.shields.io/badge/Veri%20Kayna%C4%9F%C4%B1-OpenAlex%20API%20(50%20%C3%9Cniversite)-16a34a)
![Tests](https://img.shields.io/badge/Birim%20Testleri-Ge%C3%A7ti-brightgreen)

Türkiye'deki **50 üniversitenin** Bilgisayar Mühendisliği / Bilgisayar Bilimleri bölümlerinde görev yapan **2.046 akademisyenin** uzmanlık alanlarını **OpenAlex API** üzerinden toplayıp temizleyen, sıfırdan tasarlanmış **dört farklı yönsüz graf** yapısıyla modelleyen, benzerlik/merkezilik algoritmalarını çalıştıran ve sonuçları görselleştiren modüler bir Python uygulamasıdır.

---

## Veri Seti ve Modelleme Özeti

Sistem aynı veri setinden farklı analitik sorulara yanıt veren **4 ayrı yönsüz graf** inşa eder:

| Graf Adı | Düğüm Türleri | Düğüm Sayısı | Kenar Sayısı | Kenar Ağırlığı | Yanıtladığı Analitik Soru |
|---|---|---:|---:|---|---|
| **Akademisyen–Alan** | Akademisyen (`A`), Alan (`F`) | 2.271 | 7.844 | Ağırlıksız (`1`) | Kim hangi uzmanlık alanlarında çalışıyor? |
| **Akademisyen Benzerlik** | Akademisyen (`A`) | 2.046 | 274.558 | Jaccard Benzerliği | Kim kime benziyor, kimler ortak çalışma yürütebilir? |
| **Alan Birliktelik** | Çalışma Alanı (`F`) | 225 | 3.666 | Birlikte Görülme Sayısı | Hangi araştırma alanları birbiriyle sık birlikte çalışılıyor? |
| **Üniversite–Alan** | Üniversite (`U`), Alan (`F`) | 275 | 3.473 | Akademisyen Sayısı | Hangi üniversite hangi araştırma alanlarında güçlü? |

---

## Desteklenen Algoritmalar ve Özellikler

### Zorunlu Graf Sorguları ve Algoritmalar
1. **Temel Sorgular:** Alan bazlı akademisyen listeleme, akademisyenin çalışma alanları ve üniversite bazlı akademik kadro sorgulama.
2. **En Kısa Bağlantı Yolu (BFS):** İki akademisyen arasındaki en kısa uzmanlık zincirini *Akademisyen–Alan* iki parçalı (bipartite) grafı üzerinde **Genişlik Öncelikli Arama (BFS)** ile bulma (`Akademisyen 1 → Ortak Alan → ... → Akademisyen 2`).
3. **Merkezi Düğümler (Derece Merkeziliği):** En çok farklı alanda çalışan akademisyenler ve en yoğun çalışılan araştırma konuları.
4. **Bağlantılı Bileşen Analizi:** Benzerlik grafındaki ayrık alt ağların, en büyük bileşen boyutunun ve izole düğümlerin BFS ile tespiti.
5. **Jaccard Akademisyen Benzerliği:** Seçilen akademisyene en yüksek Jaccard benzerliğine sahip ilk $k$ araştırmacının sıralanması:
   $$J(A, B) = \frac{|A \cap B|}{|A| + |B| - |A \cap B|}$$
6. **Üniversite Uzmanlık Profili & Kosinüs Benzerliği:** Üniversitelerin en güçlü olduğu 5 alanın çıkarılması ve alan vektörleri üzerinden kosinüs benzerliğiyle en benzer üniversite çiftlerinin bulunması.
7. **Üniversiteler Arası İşbirliği Önerisi:** Farklı kurumlarda görev yapan en yüksek Jaccard uyumuna sahip akademisyen çiftlerinin tespiti.
8. **Nadir Alanlar & Klasik Danışman Önerisi:** Yalnızca 1–2 üniversitede çalışılan niş konuların bulunması ve öğrenci ilgi alanlarına göre üniversite filtreli danışman sıralaması.

### Bonus Özellikler
- **Topluluk Tespiti (Modularity Community Detection):** Akademisyen benzerlik ağındaki doğal araştırma kümelerinin tespit edilip üniversite sınırlarını aşıp aşmadığının analizi.
- **Alan Hiyerarşisi ve Hiyerarşik Danışman Önerisi:** Üst-alt kavram ağacı (*Artificial Intelligence → Machine Learning → Deep Learning / NLP / Computer Vision* vb.) üzerinden OpenAlex alt başlıklarını eşleştirerek ağırlıklı danışman önerisi sunma.
- **Etkileşimli Tarayıcı Ağı (`vis-network` HTML):** Düğümlerine tıklanabilen, arama kutusuyla odaklanılabilen ve yakınlaştırılabilen bağımsız etkileşimli `.html` ağ çıktısı üretimi.

---

## Deneysel Performans Analizi (Kaba Kuvvet vs. Inverted Index)

Akademisyen çiftleri arasındaki Jaccard benzerliği iki farklı yaklaşımla hesaplanıp `time.perf_counter()` ile karşılaştırılmıştır:
- **Yöntem A — Kaba Kuvvet ($\mathcal{O}(N^2)$):** Tüm $\binom{N}{2}$ akademisyen çiftlerini doğrudan karşılaştırır.
- **Yöntem B — Ters İndeks / Inverted Index:** `alan → [akademisyenler]` sözlüğü kurarak yalnızca en az bir ortak alanı bulunan çiftleri değerlendirir.

| Akademisyen ($N$) | Tüm Çift Sayısı $\binom{N}{2}$ | Ortak Alanlı Çift | Kaba Kuvvet (sn) | Inverted Index (sn) | Hızlanma | Sonuç Eşitliği |
|---:|---:|---:|---:|---:|---:|---|
| 511 | 130.305 | 14.309 | 0.05902 | 0.01654 | **3.6x** | Evet |
| 1.023 | 522.753 | 61.471 | 0.24845 | 0.08678 | **2.9x** | Evet |
| 1.534 | 1.175.811 | 153.252 | 0.60053 | 0.19674 | **3.1x** | Evet |
| 2.046 | 2.092.035 | 274.558 | 1.15103 | 0.36982 | **3.1x** | Evet |

---

## Ağ Görselleştirmeleri

| Performans Karşılaştırması | Genel Alan İlişki Ağı |
|---|---|
| ![Performans Grafiği](docs/images/performans.png) | ![Genel Alan Ağı](docs/images/genel_alan_agi.png) |

| Çalışma Alanı Yakın Çevre Alt Grafı | Üniversite Güçlü Alanlar Alt Grafı |
|---|---|
| ![Alt Alan Grafı](docs/images/alt_alan.png) | ![Alt Üniversite Grafı](docs/images/alt_universite.png) |

---

## Proje Yapısı

```text
academic-expertise-network/
├── main.py                  # Hata korumalı etkileşimli komut satırı arayüzü (18 menü işlevi)
├── models.py                # Akademisyen OOP veri modeli
├── data_loader.py           # JSON/CSV okuma, Türkçe alan normalizasyonu, tekilleştirme ve hata raporu
├── graf.py                  # Sıfırdan komşuluk sözlüğü tabanlı yönsüz ağırlıklı/ağırlıksız Graf sınıfı
├── graf_olustur.py          # 4 farklı graf modelinin inşa fonksiyonları
├── graf_algoritmalari.py    # BFS en kısa yol, bağlı bileşenler, derece sıralaması ve kosinüs benzerliği
├── benzerlik.py             # Kaba kuvvet ve Inverted Index tabanlı Jaccard benzerlik motoru
├── sistem.py                # Tüm sorgu ve öneri algoritmalarını birleştiren ana servis katmanı
├── performans.py            # Ölçeklenebilirlik deneyleri, CSV ve karşılaştırma grafiği üretimi
├── gorsellestirme.py        # NetworkX + Matplotlib genel ağ ve merkez odaklı alt graf çizimleri
├── bonus.py                 # Topluluk tespiti, alan hiyerarşisi ve etkileşimli HTML ağ üreteci
├── veri_toplama/
│   ├── openalex_topla.py    # 50 Türkiye üniversitesi için OpenAlex API veri toplama betiği
│   └── birlestir.py         # Ham veri dosyalarını temizleyip JSON ve CSV formatında birleştirme
├── data/
│   ├── akademisyenler.json  # Temizlenmiş 2.046 akademisyen veri seti (JSON)
│   └── akademisyenler.csv   # Temizlenmiş veri seti (CSV)
├── docs/images/             # Örnek ağ ve performans görselleri
├── tests/
│   └── test_sistem.py       # Otomatik birim testleri (unittest)
└── requirements.txt         # Python bağımlılıkları
```

---

## Kurulum ve Çalıştırma

### 1. Ortam Kurulumu

```bash
git clone https://github.com/yemreaydinli/academic-expertise-network.git
cd academic-expertise-network

python -m venv venv
# Windows (PowerShell)
venv\Scripts\pip install -r requirements.txt
# Linux / macOS
venv/bin/pip install -r requirements.txt
```

### 2. Uygulamayı Başlatma

```bash
# Varsayılan JSON veri setiyle (data/akademisyenler.json) çalıştırma
python main.py

# Alternatif olarak CSV veri setiyle çalıştırma
python main.py data/akademisyenler.csv
```

### 3. Birim Testlerini Çalıştırma

```bash
python -m unittest discover -s tests -v
```

---

## Geliştirici

**Yunus Emre Aydınlı**
- GitHub: [@yemreaydinli](https://github.com/yemreaydinli)

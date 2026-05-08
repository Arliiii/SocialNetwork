# 🔗 Bitcoin OTC Sosyal Ağ Analizi - Streamlit Arayüzü

Modern ve interaktif Bitcoin OTC ağı analiz platformu. Notebook'taki tüm analizleri web arayüzünde gerçekleştirin.

## 🚀 Başlangıç

### 1️⃣ Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 2️⃣ Uygulamayı Çalıştırın

```bash
streamlit run app.py
```

Tarayıcı otomatik olarak açılacak: `http://localhost:8501`

---

## 📋 Gereksinimler

- **Python 3.8+**
- **Streamlit**: Web arayüzü
- **Plotly**: İnteraktif grafikler
- **NetworkX**: Ağ analizi
- **Pandas & NumPy**: Veri işleme

---

## 📂 Dosya Yapısı

```
SAA/
├── app.py                          # Ana Streamlit uygulaması
├── requirements.txt                # Python bağımlılıkları
├── README.md                       # Bu dosya
├── soc-sign-bitcoinotc.csv        # Bitcoin OTC veri seti
├── duzen.ipynb                     # Jupyter notebook (referans)
└── bitcoin_otc_sna_outputs/       # Çıktı klasörü
    ├── tables/                     # CSV tablolar
    └── interactive_html/           # İnteraktif HTML görseller
```

---

## 🎯 Özellikller

### Sol Sidebar (Yapılandırma)
- 📁 **CSV Yükleme**: Veri seti seçin
- 🎯 **TOP_N Slider**: Görselleştirilecek düğüm sayısı (50-1000)
- 📊 **Analiz Türü Seçimi**: 5 farklı analiz
- 📐 **Grafik Boyutu**: Yükseklik ve genişlik ayarı
- ▶️ **Analizi Çalıştır**: Başlat butonu

### Analiz Türleri

#### 1️⃣ Genel Ağ Görselleştirmesi
- İnteraktif Plotly ağ grafiği
- Düğüm boyutu: toplam degree'ye göre
- Renk: Viridis colorscale
- Hover: Düğüm ID, degree'ler

#### 2️⃣ Merkezilik Ölçütleri (2x2 Grid)
- **Degree Centrality**: En bağlantılı düğümler
- **Closeness Centrality**: Merkeze yakın düğümler
- **Eigenvector Centrality**: Önemli düğümlere bağlı olanlar
- **PageRank**: Yönlü ağda otorite

Özellikler:
- Aynı layout (karşılaştırma için)
- İlk 5 düğüm etiketli
- Merkezilik değerine göre düğüm boyutu

#### 3️⃣ Topluluk Analizi
- Greedy Modularity algoritması (hızlı)
- Farklı renkler = farklı topluluklar
- Modularity puanı gösterilir
- Topluluk sayısı metriği

#### 4️⃣ Dayanıklılık Analizi
- En yüksek degree düğümler sırayla kaldırılır
- Bağlı bileşen oranı izlenir
- Ağın kritik düğümlere bağımlılığını gösterir
- Tablo ve grafik görünümü

#### 5️⃣ Temel İstatistikler
- Düğüm sayısı, kenar sayısı
- Yoğunluk, ortalama derece
- Bileşen sayısı, kümeleme katsayısı
- CSV export

---

## 📊 Veri Seti

**Bitcoin OTC (Over-The-Counter) Ağı**
- **Kaynağı**: Stanford Network Analysis Project (SNAP)
- **Düğüm**: Bitcoin OTC kullanıcıları (~5,880)
- **Kenar**: Kullanıcılar arası güven/güvensizlik değerlendirmeleri (~35,500)
- **Ağ Tipi**: Yönlü, ağırlıklı, işaretli
- **Rating Aralığı**: -10 ile +10 (negatif = güvensizlik)

---

## 🎨 Tasarım

### Tema
- Koyu tema (modern görünüm)
- Mavi accent renkleri (#79c0ff)
- Responsive düzen

### İnteraktivite
- Tüm grafikler Plotly ile (zoom, pan, hover)
- Dinamik slider ve radio butonlar
- Gerçek zamanlı hesaplama

### Export Seçenekleri
- 📥 **HTML**: Tüm grafikler
- 📊 **CSV**: Tablo verileri
- 🖼️ **PNG**: (Kaleido ile PNG export desteği)

---

## 🔧 Teknik Detaylar

### Modüler Yapı
```python
# Görselleştirme fonksiyonları
create_general_network_viz()
create_centrality_grid()
create_community_viz()
create_resilience_chart()

# Hesaplama fonksiyonları
load_graph_data()
calculate_centrality_metrics()

# Export
export_figure_html()
```

### Cache Mekanizması
- `@st.cache_resource`: Ağ verisi (kalıcı)
- `@st.cache_data`: Merkezilik ölçütleri (geçici)
- Hızlı yeniden çalıştırma

### Hata Yönetimi
- Try-except blokları tüm fonksiyonlarda
- Anlaşılır hata mesajları
- Fallback mekanizmaları

---

## 📈 Örnek Kullanım

### 1. Başlayın
```bash
streamlit run app.py
```

### 2. CSV Yükleyin
- `soc-sign-bitcoinotc.csv` seçin

### 3. Parametreleri Ayarlayın
- TOP_N: 300
- Grafik boyutu: 1000×750

### 4. Analiz Seçin
- "Merkezilik Ölçütleri" → Dört merkezilik ölçütünü karşılaştırın

### 5. Dışa Aktarın
- "📥 HTML'yi İndir" → Grafiği kaydedin

---

## ⚠️ Bilinen Sınırlamalar

- **Büyük ağlar**: TOP_N > 500 yavaşlayabilir
- **Betweenness**: Hızlı hesaplama için top düğümlerle sınırlandırılmış
- **Closeness**: Pivot noktaları ile yaklaşık hesaplama

---

## 🔗 İlgili Dosyalar

- `duzen.ipynb`: Orijinal Jupyter notebook
- `final.ipynb`: Alternatif notebook versiyonu
- `bitcoin_otc_sna_outputs/`: Hesaplanmış veriler

---

## 📧 İletişim & Geliştirme

Sorunlar veya öneriler için:
1. Logları kontrol edin
2. CSV dosyasının formatını doğrulayın
3. Python sürümünü güncelleyin

---

## 📜 Lisans

Bu proje akademik araştırma amaçlı kullanılmaktadır.  
Veri kaynağı: Stanford Network Analysis Project (SNAP)

---

**Sürüm**: 1.0  
**Son Güncelleme**: Mayıs 2026  
**Geliştirici**: Bitcoin OTC Ağ Analizi Ekibi
"# SocialNetwork" 
"# SocialNetwork" 

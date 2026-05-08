# 🚀 Hızlı Başlangıç Kılavuzu

Bitcoin OTC Ağ Analizi Streamlit Uygulamasını 1 dakikada hazırlayın!

---

## 📌 Adım 1: Ortamı Hazırlayın

### Windows:
1. **Masaüstünde** sağ tıklayın → PowerShell veya Komut İstemi aç
2. Aşağıdaki komutu çalıştırın:
   ```bash
   cd "OneDrive - samsun.edu.tr\Desktop\SAA"
   ```

### Linux/Mac:
```bash
cd ~/Desktop/SAA
```

---

## 🎯 Adım 2: Uygulamayı Başlatın

### Seçenek A: Otomatik (Önerilen)

**Windows:**
- `RUN_APP.bat` dosyasına çift tıklayın
- Veya terminalde:
  ```bash
  RUN_APP.bat
  ```

**Linux/Mac:**
```bash
chmod +x run_app.sh
./run_app.sh
```

### Seçenek B: Manuel

**Windows (PowerShell):**
```powershell
# Virtual environment oluştur (ilk defa)
python -m venv venv

# Aktifleştir
.\venv\Scripts\Activate.ps1

# Bağımlılıkları yükle
pip install -r requirements.txt

# Streamlit'i başlat
streamlit run app.py
```

**Linux/Mac:**
```bash
# Virtual environment oluştur
python3 -m venv venv

# Aktifleştir
source venv/bin/activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# Streamlit'i başlat
streamlit run app.py
```

---

## 🌐 Adım 3: Web Tarayıcıda Açın

Otomatik olarak açılacak. Değilse:
```
http://localhost:8501
```

---

## 📋 İlk Kullanım Kontrol Listesi

- [ ] Python 3.8+ yüklü mü? → `python --version`
- [ ] CSV dosyası yüklü mü? → `soc-sign-bitcoinotc.csv` var mı?
- [ ] Tarayıcı açıldı mı? → http://localhost:8501
- [ ] Sidebar'da "CSV Dosyası Yükle" var mı?

---

## 🎮 Temel Kullanım

### 1️⃣ CSV Dosyasını Seçin
- Sol sidebar → "📁 CSV Dosyası Yükle"
- `soc-sign-bitcoinotc.csv` seçin

### 2️⃣ Analiz Türünü Seçin
- **Genel Ağ Görselleştirmesi**: Tüm ağın yapısını görün
- **Merkezilik Ölçütleri**: 4'lü grid'de en önemli düğümleri karşılaştırın
- **Topluluk Analizi**: Ağdaki grupları keşfedin
- **Dayanıklılık Analizi**: Ağ ne kadar robust?
- **Temel İstatistikler**: Sayılar ve rakamlar

### 3️⃣ Parametreleri Ayarlayın
- **TOP_N**: Kaç düğüm gösterilsin? (300 uygun başlangıç)
- **Grafik Boyutu**: Yükseklik × Genişlik

### 4️⃣ Analizi Çalıştırın
- "▶️ Analizi Çalıştır" butonuna tıklayın

### 5️⃣ Sonuçları Dışa Aktarın
- "📥 HTML'yi İndir" → Grafiği kaydedin
- "📊 CSV'yi İndir" (istatistikler için)

---

## 🔧 Sorun Giderme

### ❌ "Python bulunamadı"
- Python 3.8+ yükleyin: https://www.python.org/downloads/
- PATH'e eklediğinizden emin olun

### ❌ "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### ❌ "CSV yüklenemedi"
- Dosyanın `soc-sign-bitcoinotc.csv` olduğundan emin olun
- Format: `source,target,rating,time` (başlık yok)

### ❌ Uygulamaya bağlanamıyor
```bash
# Başka bir port kullan
streamlit run app.py --server.port 8502
```

---

## 💡 İpuçları

| Durum | Çözüm |
|-------|-------|
| Grafikler yavaş | TOP_N'yi küçültün (300 → 200) |
| RAM yetersiz | Virtual machine ayarlarını artırın |
| Merkezilik çok uzun sürüyor | "Topluluk Analizi" seçin |
| Tahta paylaşmak istiyorum | HTML'yi indirip açın |

---

## 📞 İletişim

Sorun varsa:
1. Logları okuyun (terminal çıktısı)
2. CSV formatını kontrol edin
3. Python sürümünü güncelleyin

---

## 🎯 Sonraki Adımlar

✅ Uygulamayı başarıyla çalıştırdınız!

Şimdi:
- 🔍 Farklı TOP_N değerleri deneyin
- 📊 Tüm analiz türlerini keşfedin
- 💾 Sonuçları dışa aktarın
- 🌐 Tarayıcıda interaktif grafikleri keşfedin

---

**Keyifli analizler!** 🚀

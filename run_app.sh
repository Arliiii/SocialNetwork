#!/bin/bash
# Bitcoin OTC Streamlit Uygulaması - Hızlı Başlangıç (Linux/Mac)

echo ""
echo "========================================"
echo " Bitcoin OTC Network Analysis"
echo " Streamlit Arayüzü"
echo "========================================"
echo ""

# Python kontrolü
if ! command -v python3 &> /dev/null; then
    echo "[HATA] Python yüklü değil!"
    echo "Lütfen Python 3.8+ yükleyip tekrar deneyin."
    exit 1
fi

python3 --version
echo "[✓] Python tespit edildi"
echo ""

# Virtual environment oluştur
if [ ! -d "venv" ]; then
    echo "[*] Virtual environment oluşturuluyor..."
    python3 -m venv venv
    echo "[✓] Virtual environment oluşturuldu"
    echo ""
fi

# Virtual environment'ı aktifleştir
echo "[*] Virtual environment aktifleştiriliyor..."
source venv/bin/activate
echo "[✓] Virtual environment aktif"
echo ""

# Bağımlılıkları yükle
echo "[*] Bağımlılıklar yükleniyor (ilk defa ~ 2-3 dakika)..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[HATA] Bağımlılıklar yüklenemedi!"
    exit 1
fi
echo "[✓] Bağımlılıklar yüklenmiş"
echo ""

# Streamlit uygulamasını başlat
echo "[*] Streamlit uygulaması başlatılıyor..."
echo ""
echo "    Web arayüzü: http://localhost:8501"
echo "    Kapatmak için: Ctrl+C tuşlarına basın"
echo ""

streamlit run app.py

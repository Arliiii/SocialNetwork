@echo off
REM Bitcoin OTC Streamlit Uygulaması - Hızlı Başlangıç (Windows)

echo.
echo ========================================
echo  Bitcoin OTC Network Analysis
echo  Streamlit Arayüzü
echo ========================================
echo.

REM Python kontrolü
python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python yüklü değil veya PATH'e eklenmedi!
    echo Lütfen Python 3.8+ yükleyip tekrar deneyin.
    pause
    exit /b 1
)

echo [✓] Python tespit edildi
echo.

REM Virtual environment oluştur (isteğe bağlı)
if not exist "venv" (
    echo [*] Virtual environment oluşturuluyor...
    python -m venv venv
    echo [✓] Virtual environment oluşturuldu
    echo.
)

REM Virtual environment'ı aktifleştir
echo [*] Virtual environment aktifleştiriliyor...
call venv\Scripts\activate.bat
echo [✓] Virtual environment aktif
echo.

REM Bağımlılıkları yükle
echo [*] Bağımlılıklar yükleniyor (ilk defa ~ 2-3 dakika)...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [HATA] Bağımlılıklar yüklenemedi!
    pause
    exit /b 1
)
echo [✓] Bağımlılıklar yüklenmiş
echo.

REM Streamlit uygulamasını başlat
echo [*] Streamlit uygulaması başlatılıyor...
echo.
echo    Web arayüzü: http://localhost:8501
echo    Kapatmak için: Ctrl+C tuşlarına basın
echo.
streamlit run app.py

pause

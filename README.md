# Ankara ACO Projesi

Ankara İl Millî Eğitim Müdürlüğü’nden başlayan, 15 okulun her birine bir kez uğrayıp müdürlüğe dönen yaklaşık en kısa turu Karınca Kolonisi Optimizasyonu (ACO) ile arar. Uygulama Streamlit arayüzü, Google Maps istemcisi, veri dosyaları ve açıklamalı Jupyter notebook içerir.

## Veri modları

- **Örnek veri (sentetik):** API anahtarı istemez. Koordinatlar, kenar ağırlıkları ve harita çizgisi eğitim amaçlı sentetiktir. Google Maps yol sonucu değildir; arayüzde bu şekilde etiketlenir.
- **Google Maps API:** CSV’deki 16 adres Geocoding ile koordinata çevrilir; Distance Matrix API sürüş uzaklıklarını kilometre cinsinden, yönlü 16×16 matris olarak verir. Bulunan sıralı turun yol geometrisi Directions API’den alınır. Yerel önbellek GitHub dışında tutulur.

CSV, 15 ayrı Ankara ilçesinde birer okul ve başlangıç müdürlüğünü içerir. Gerçek API modu kullanılmadan önce okul adreslerini CSV’de güncel ve doğrulanmış tam adreslerle kontrol edin. Örnek mod hiçbir zaman bu adreslerin Google'da bulunduğunu iddia etmez.

Okul adları Ankara İl Millî Eğitim Müdürlüğünün yayımladığı [Ankara okul listesi](https://ankaraarge.meb.gov.tr/meb_iys_dosyalar/2022_10/20154332_okul_listesi.pdf) ve ilgili [resmî MEB okul sayfaları](https://turktelekomilkokulu.meb.k12.tr/) temel alınarak seçilmiştir. Okul adresleri Geocoding çağrısında okul adı ve ilçe bilgisiyle çözümlenir; bir okulun adı/adresi değişmişse API modundan önce CSV’yi güncelleyin.

## Kurulum

Python 3.10 veya üzeri önerilir.

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    streamlit run app.py

Uygulama açıldığında sol panelden **Örnek veri (sentetik)** seçip parametreleri düzenleyin ve algoritmayı çalıştırın.

## Google Maps API'yi etkinleştirme

1. Google Cloud Console'da proje oluşturun, faturalandırmayı yapılandırın.
2. Geocoding API, Distance Matrix API ve Directions API'yi etkinleştirin.
3. API anahtarını oluşturup mümkünse API ve uygulama kısıtlamaları koyun.
4. .streamlit/secrets.toml.example dosyasını .streamlit/secrets.toml adıyla kopyalayın.
5. Dosyadaki GOOGLE_MAPS_API_KEY alanına kendi anahtarınızı yazın. Gerçek anahtarı kaynak koda, CSV'ye veya GitHub'a koymayın.
6. Uygulamada Google Maps API modunu seçin. Anahtar bulunmuyorsa uyarı gösterilir, gerçek veri alınmış gibi sonuç üretilmez.

API çağrılarının ücret ve kota koşulları Google Cloud hesabınıza bağlıdır. Distance Matrix API çağrısı 16 başlangıç ve 16 hedef ile 256 öğe içerebilir. İlgili API ürünlerinin proje hesabınızda etkin olduğundan emin olun.

## ACO yaklaşımı

src/aco.py hazır optimizasyon paketi kullanmadan tur kurma olasılıklarını hesaplar. Karınca, mevcut düğümden ziyaret edilmemiş düğümlere feromon gücü (α) ve ters mesafe sezgiseli (β) üzerinden olasılıkla ilerler. Tur tamamlanınca başlangıç düğümüne yönlü dönüş kenarı da maliyete katılır. Feromon buharlaştırılır, tur kenarlarına katkı bırakılır ve şimdiye kadarki en iyi tur korunur. seed tekrarlanabilirliği sağlar.

ACO sezgisel bir yöntemdir; genel durumda matematiksel olarak kanıtlanmış optimum garantisi vermez. Google sürüş mesafeleri yönlü değerlendirilir.

## Notebook

notebooks/aco_yol_optimizasyonu.ipynb dosyasını Jupyter veya VS Code ile açın. İlk hücre öğrenci bilgilerini içerir. Notebook örnek modu varsayılanıyla API anahtarı olmadan çalışır; API adımları, anahtar bulunduğunda etkinleştirilebilecek biçimde açıklanır.

## Testler

    python -m pytest -q

Testler 16 düğümlü örnek matris, deterministik seed, 15 okulun tekil ziyareti, başlangıca dönüş, pozitif toplam mesafe, yönlü kenar hesabı ve geçersiz girdiyi denetler.

## GitHub'a yükleme

.gitignore, .env, .streamlit/secrets.toml, önbellek, sanal ortam ve geçici dosyaları dışlar. secrets.toml.example yalnızca yer tutucu içerir ve repoya eklenebilir.

    git init
    git add .
    git status
    git commit -m "Ankara ACO rota optimizasyonu projesini ekle"
    git branch -M main
    git remote add origin https://github.com/KULLANICI_ADI/REPO_ADI.git
    git push -u origin main

git status çıktısında gerçek secrets.toml veya anahtar bulunmadığını yüklemeden önce kontrol edin.

## Dosya yapısı

    Ankara_ACO_Projesi/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── .streamlit/secrets.toml.example
    ├── data/okullar.csv
    ├── src/
    │   ├── __init__.py
    │   ├── aco.py
    │   ├── google_maps.py
    │   ├── konumlar.py
    │   └── mesafe.py
    ├── notebooks/aco_yol_optimizasyonu.ipynb
    └── tests/test_aco.py

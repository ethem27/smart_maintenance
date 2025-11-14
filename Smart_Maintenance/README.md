# Smart Maintenance - Fabrika Bakım Takip Sistemi

Bu proje, modern ve kullanıcı dostu bir web tabanlı fabrika bakım takip sistemi prototipidir. Sistem, fabrika yöneticilerinin makinelerini yönetmesine ve bakım/arıza kayıtları oluşturmasına, teknisyenlerin ise bu kayıtları görüntüleyip güncellemesine olanak sağlar.

![Smart Maintenance](image/login.png)

## 🎯 Özellikler

### 👥 İki Kullanıcı Türü
- **Fabrika Yöneticisi:** Fabrika tanımlama, makine ekleme, bakım/arıza kaydı oluşturma, makine ve kayıt listelerini görüntüleme, bakım takvimi, QR kod oluşturma
- **Teknisyen:** Atanan bakım/arıza kayıtlarını görüntüleme, atanmamış kayıtları alma, kayıt durumlarını güncelleme (devam ediyor, tamamlandı)

### 🔧 Makine Yönetimi
- ✅ Makine ekleme (ad, tür, model no, seri no, durum, bakım aralığı, son bakım tarihi)
- ✅ Makine listesi görüntüleme
- ✅ Makine düzenleme ve silme
- ✅ Makine detay sayfası
- ✅ Makine durumu takibi (aktif, beklemede, arızalı)
- ✅ QR kod oluşturma ve yazdırma

### 📋 Bakım ve Arıza Takibi
- ✅ Bakım bildirimi oluşturma
- ✅ Arıza kaydı oluşturma
- ✅ Öncelik seviyesi belirleme (düşük, normal, yüksek)
- ✅ Durum takibi (beklemede, devam ediyor, tamamlandı)
- ✅ Teknisyen atama ve takibi
- ✅ Bakım geçmişi görüntüleme
- ✅ Bakım takvimi
- ✅ Yaklaşan bakım uyarıları

### 📊 Dashboard ve İstatistikler
- ✅ İstatistik kartları (toplam makine, aktif makine, kayıt sayıları)
- ✅ Interaktif grafikler (Chart.js)
- ✅ Makine durumu dağılımı
- ✅ Kayıt durumu dağılımı
- ✅ Arama ve filtreleme özellikleri

### 🎨 Modern Tasarım
- ✅ Gradient renkler ve animasyonlar
- ✅ Responsive tasarım
- ✅ Kullanıcı dostu arayüz
- ✅ Türkçe dil desteği

## 📸 Ekran Görüntüleri

### Giriş Sayfası
![Login](image/login.png)

### Fabrika Paneli
![Fabrika Paneli](image/fabrikapaneli.png)

### Yeni Makine Ekleme
![Yeni Makine Ekle](image/yenimakinaekle.png)

### Bakım Kaydı Oluşturma
![Bakım Kaydı](image/bakımkaydı.png)

### Bakım Takvimi
![Bakım Takvimi](image/bakımtakvimi.png)

### Makine QR Kodu
![Makine QR Kodu](image/makinaqr.png)

### Teknisyen Paneli
![Teknisyen Paneli](image/teknisyenanel.png)

### Teknisyen Kayıt Detayı
![Teknisyen Kayıt Detayı](image/kayıtdetayıteknisyen.png)

## 🚀 Kurulum

### Gereksinimler
- Python 3.7 veya üzeri
- pip (Python paket yöneticisi)

### Adımlar

1. **Projeyi klonlayın veya indirin:**
```bash
git clone <repository-url>
cd Smart_Maintenance
```

2. **Gerekli paketleri yükleyin:**
```bash
pip install -r requirements.txt
```

3. **Uygulamayı çalıştırın:**
```bash
python app.py
```

4. **Tarayıcınızda şu adrese gidin:**
```
http://localhost:5000
```

## 👤 Örnek Kullanıcılar

### Fabrika Yöneticileri:
- **ABC Metal:** 
  - Kullanıcı adı: `manager_abc`
  - Şifre: `manager123`
  
- **Delta Gıda:**
  - Kullanıcı adı: `manager_delta`
  - Şifre: `manager123`
  
- **Nova Tekstil:**
  - Kullanıcı adı: `manager_nova`
  - Şifre: `manager123`

### Teknisyenler:
- **Teknisyen 1:**
  - Kullanıcı adı: `tech1`
  - Şifre: `tech123`
  
- **Teknisyen 2:**
  - Kullanıcı adı: `tech2`
  - Şifre: `tech123`
  
- **Teknisyen 3:**
  - Kullanıcı adı: `tech3`
  - Şifre: `tech123`

## 💾 Veritabanı

Sistem SQLite veritabanı kullanmaktadır. İlk çalıştırmada `maintenance.db` dosyası otomatik olarak oluşturulur ve örnek veriler eklenir:

- 3 örnek fabrika (ABC Metal, Delta Gıda, Nova Tekstil)
- 3 fabrika yöneticisi
- 3 teknisyen
- 6 örnek makine (CNC Tezgahı, Pres Makinesi, Dolum Hattı, Paketleme Hattı, Boyama Robotu, Kesme Makinesi)

## 📁 Proje Yapısı

```
Smart_Maintenance/
├── app.py                              # Flask uygulaması ve route'lar
├── requirements.txt                    # Python bağımlılıkları
├── README.md                           # Bu dosya
├── maintenance.db                      # SQLite veritabanı (otomatik oluşturulur)
├── image/                              # Uygulama ekran görüntüleri
│   ├── login.png
│   ├── fabrikapaneli.png
│   ├── yenimakinaekle.png
│   ├── bakımkaydı.png
│   ├── bakımtakvimi.png
│   ├── makinaqr.png
│   ├── teknisyenanel.png
│   └── kayıtdetayıteknisyen.png
├── templates/                          # HTML şablonları
│   ├── base.html                       # Temel template
│   ├── login.html                      # Giriş sayfası
│   ├── register.html                   # Kayıt sayfası
│   ├── factory_dashboard.html          # Fabrika yöneticisi paneli
│   ├── add_machine.html                # Makine ekleme sayfası
│   ├── edit_machine.html               # Makine düzenleme sayfası
│   ├── machine_detail.html             # Makine detay sayfası
│   ├── machine_qr.html                 # QR kod sayfası
│   ├── create_maintenance_record.html  # Bakım/Arıza kaydı oluşturma
│   ├── maintenance_calendar.html       # Bakım takvimi
│   ├── record_detail.html              # Kayıt detay sayfası
│   ├── technician_dashboard.html       # Teknisyen paneli
│   └── technician_record_detail.html   # Teknisyen kayıt detay sayfası
└── static/                             # Statik dosyalar
    └── style.css                       # CSS stil dosyası
```

## 🎮 Kullanım

### Fabrika Yöneticisi İşlemleri:

1. **Giriş Yapın:** Yukarıdaki fabrika yöneticisi hesaplarından biriyle giriş yapın veya yeni hesap oluşturun.

2. **Makine Ekleme:**
   - "Yeni Makine Ekle" butonuna tıklayın
   - Makine bilgilerini doldurun (ad, tür, model no, seri no, durum, bakım aralığı, son bakım tarihi)
   - "Makine Ekle" butonuna tıklayın

3. **Makine Yönetimi:**
   - Makine listesinden makineye tıklayarak detay sayfasını görüntüleyin
   - Makineyi düzenlemek için ✏️ ikonuna tıklayın
   - QR kod oluşturmak için 📱 ikonuna tıklayın
   - Makineyi silmek için 🗑️ ikonuna tıklayın (kayıt yoksa)

4. **Bakım/Arıza Kaydı Oluşturma:**
   - "Bakım/Arıza Kaydı Oluştur" butonuna tıklayın
   - Makine seçin
   - Kayıt türünü seçin (Bakım veya Arıza)
   - Açıklama ve öncelik seviyesini belirleyin
   - "Kayıt Oluştur" butonuna tıklayın

5. **Bakım Takvimi:**
   - "Bakım Takvimi" butonuna tıklayın
   - Yaklaşan bakım tarihlerini görüntüleyin
   - Geciken bakımlar için uyarılar görüntülenir

6. **Dashboard İstatistikleri:**
   - Ana panelde istatistik kartları görüntülenir
   - Grafikler ile makine ve kayıt durumları görselleştirilir
   - Arama ve filtreleme ile kayıtları kolayca bulabilirsiniz

### Teknisyen İşlemleri:

1. **Giriş Yapın:** Yukarıdaki teknisyen hesaplarından biriyle giriş yapın veya yeni hesap oluşturun.

2. **Atanan Kayıtları Görüntüleme:**
   - Ana panelde size atanan kayıtlar listelenir
   - Kayıt detaylarını görüntülemek için "Detay" butonuna tıklayın

3. **Atanmamış Kayıtları Alma:**
   - "Atanmamış Bekleyen Kayıtlar" bölümünden kayıtları görüntüleyin
   - Bir kaydı almak için "Al" butonuna tıklayın
   - Kayıt otomatik olarak size atanır ve durumu "Devam Ediyor" olarak güncellenir

4. **Kayıt Durumunu Güncelleme:**
   - Kayıt detay sayfasında durum güncelleme formunu kullanın
   - Durumu "Devam Ediyor" veya "Tamamlandı" olarak güncelleyin
   - "Güncelle" butonuna tıklayın

## 🛠️ Teknolojiler

- **Backend:** Python Flask
- **Veritabanı:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Güvenlik:** Werkzeug password hashing
- **Template Engine:** Jinja2
- **Grafikler:** Chart.js
- **QR Kod:** qrcode, Pillow

## ✨ Özellikler

### Mevcut Özellikler:
- ✅ Kullanıcı girişi ve oturum yönetimi
- ✅ Kullanıcı kaydı (fabrika yöneticisi ve teknisyen)
- ✅ Fabrika yöneticisi paneli
- ✅ Teknisyen paneli
- ✅ Makine yönetimi (ekleme, düzenleme, silme, detay)
- ✅ Bakım/Arıza kayıt yönetimi
- ✅ Durum takibi
- ✅ Öncelik seviyeleri
- ✅ Bakım takvimi
- ✅ Yaklaşan bakım uyarıları
- ✅ QR kod oluşturma
- ✅ Dashboard istatistikleri
- ✅ Interaktif grafikler
- ✅ Arama ve filtreleme
- ✅ Türkçe arayüz
- ✅ Modern ve responsive tasarım

### Sınırlamalar:
- ⚠️ Bu bir prototip sistemdir ve üretim ortamı için uygun değildir
- ⚠️ Veritabanı dosyası (`maintenance.db`) proje dizininde saklanır
- ⚠️ Geliştirme modunda çalıştırılmaktadır (`debug=True`)
- ⚠️ API desteği yoktur (doğrudan backend-frontend etkileşimi)
- ⚠️ Dosya yükleme özelliği yoktur
- ⚠️ E-posta bildirimleri yoktur

## 🔧 Geliştirme

Uygulamayı geliştirme modunda çalıştırmak için:

```bash
python app.py
```

Uygulama `http://localhost:5000` adresinde çalışacaktır.

## 📝 Bağımlılıklar

Proje için gerekli Python paketleri `requirements.txt` dosyasında listelenmiştir:

```
Flask==3.0.0
Werkzeug==3.0.1
qrcode==7.4.2
Pillow==10.1.0
```

## 🤝 Katkıda Bulunma

Bu proje eğitim amaçlı oluşturulmuştur. Katkıda bulunmak için:

1. Projeyi fork edin
2. Yeni bir branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Değişikliklerinizi commit edin (`git commit -m 'Add some amazing feature'`)
4. Branch'inizi push edin (`git push origin feature/amazing-feature`)
5. Pull Request oluşturun

## 📄 Lisans

Bu proje eğitim amaçlı oluşturulmuştur.

## 👨‍💻 Geliştirici

Proje hakkında sorularınız veya önerileriniz için lütfen proje sahibi ile iletişime geçin.

## 🙏 Teşekkürler

Bu projeyi geliştirirken kullanılan tüm açık kaynak kütüphanelere teşekkürler.

---

**Not:** Bu sistem bir prototiptir ve üretim ortamında kullanılmadan önce güvenlik, performans ve ölçeklenebilirlik açısından gözden geçirilmelidir.

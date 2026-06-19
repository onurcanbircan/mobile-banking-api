# Mobile Banking API

Bu proje, modern bir mobil bankacılık uygulamasının arka planında çalışan, temel bankacılık süreçlerini ve kurallarını simüle eden modüler bir **Flask REST API** projesidir. Proje kapsamında veri bütünlüğü, atomik transfer işlemleri (Database Transactions) ve güvenli yetkilendirme mekanizmaları ön planda tutulmuştur.

Postman veya harici bir araca ihtiyaç duymadan, proje içinde yer alan entegre **HTML Test Paneli** üzerinden tüm sistem uçtan uca test edilebilmektedir.

---

## Öne Çıkan Özellikler & İş Kuralları

* **Güvenli Kimlik Doğrulama:** Flask Session/Token mekanizması ile yetkisiz (401 Unauthorized) erişimlerin engellenmesi.
* **Modüler Mimari:** Temiz kod prensiplerine uygun; Routing (`app.py`), Veritabanı Yönetimi (`db.py`) ve İş Mantığı (`services/`) katmanlarının ayrıştırılması.
* **Atomik Para Transferi:** SQLite `BEGIN TRANSACTION` kullanılarak, gönderici ve alıcı arasındaki para transferinin yarıda kalması durumunda verinin tutarlı kalmasının (Rollback) sağlanması.
* **Çift Kayıtlı Muhasebe Sistemi:** Her transfer işleminde gönderen için `transfer_out`, alıcı için `transfer_in` kayıtlarının loglanması.
* **Gelişmiş Filtreleme:** Hesap hareketlerinin tarih aralığına göre dinamik olarak filtrelenmesi.

---

## Kullanılan Teknolojiler

* **Backend:** Python 3.10+, Flask
* **Frontend:** HTML5, CSS3, Modern JavaScript (ES6+)
* **Veritabanı:** SQLite3

---

## Proje Yapısı

```text
mobile-banking-api/
│
├── services/
│   ├── auth_service.py       # Kayıt ve Giriş iş mantığı
│   ├── account_service.py    # Hesap açma ve listeleme kuralları
│   └── transfer_service.py   # Atomik transfer ve transaction yönetimi
│
├── templates/
│   └── index.html            # Web arayüzü (Test Paneli)
│
├── app.py                    # Flask API Endpoint tanımları (Routing)
├── db.py                     # SQLite bağlantı ve tablo oluşturma scriptleri
├── bank.db                   # SQLite Veritabanı dosyası
└── requirements.txt          # Bağımlılıklar
```

## Kurulum ve Çalıştırma

Projeyi yerelde çalıştırmak için aşağıdaki adımları takip edebilirsiniz:

1. **Projeyi klonlayın:**
   ```bash
   git clone [https://github.com/onurcanbircan/mobile-banking-api.git](https://github.com/onurcanbircan/mobile-banking-api.git)
   cd mobile-banking-api
   ```

---

2. **Sanal ortam (Virtual Environment) oluşturun ve aktif edin:**
```bash
python -m venv venv
```
- ###  On Windows:
```bash
venv\Scripts\activate
```
- ### On macOS/Linux:
```bash
source venv/bin/activate
```

---

3. **Gerekli paketleri yükleyin:**
```bash
pip install -r requirements.txt
```
4. **Run the application:**
```bash
python app.py
```
---
Mobil bankacılık uygulamasına erişmek için tarayıcınızda http://127.0.0.1:5000 adresine gidin.

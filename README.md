# 🌳 Druid Falı - Celtic Fortune Reading App

Bu uygulama, yapay zeka (Google Gemini) kullanarak Kelt druid geleneğine dayalı doğa falı okuma hizmeti sağlayan modern bir web uygulamasıdır. FastAPI backend, Docker desteği ve middleware tabanlı kimlik doğrulama sistemi içerir.

**🔐 Özellikler**: Bearer token kimlik doğrulama, conversation sistemi, Docker containerization ve Kelt druid bilgeliği tabanlı fal okuma.

## 📋 İçindekler

- [Özellikler](#özellikler)
- [Druid Falı Nedir](#druid-falı-nedir)
- [Kurulum](#kurulum)
- [Docker ile Çalıştırma](#docker-ile-çalıştırma)
- [Manuel Kurulum](#manuel-kurulum)
- [Kimlik Doğrulama](#kimlik-doğrulama)
- [API Endpoints](#api-endpoints)
- [Druid Fal Türleri](#druid-fal-türleri)
- [Dosya Yapısı](#dosya-yapısı)
- [Teknolojiler](#teknolojiler)
- [Kullanım](#kullanım)
- [Logging](#logging)

## ✨ Özellikler

- 🌲 **Kelt Druid Geleneği**: Antik Kelt bilgeliği ve doğa bağlantısı
- 🍃 **Doğa Tabanlı Fal**: Bitki, ağaç, taş ve element analizi
- 🌙 **Ay Döngüsü Falı**: Doğanın ritimlerine uygun yorumlar
- 🐺 **Totem Hayvan Keşfi**: Kişisel hayvan rehberi bulma
- 🔮 **AI Tabanlı Analiz**: Google Gemini ile görsel yorumlama
- 🔐 **Bearer Token Doğrulama**: Güvenli API erişimi
- 💬 **Conversation Sistemi**: Oturum takibi ve geçmiş
- 🐳 **Docker Desteği**: Kolay deployment
- 🌐 **CORS Desteği**: Cross-origin istekler
- 📊 **Logging Sistemi**: Detaylı log kayıtları

## 🌳 Druid Falı Nedir?

Druid falı, antik Kelt kültüründen gelen doğa temelli bir kehanet sistemidir:

### 🍂 Temel Prensipler
- **Doğa Bağlantısı**: Her şey doğa ile bağlantılıdır
- **Döngüsel Zaman**: Mevsimler ve ay döngüleri
- **Element Dengesi**: Toprak, Su, Ateş, Hava dengesi
- **Hayvan Ruhları**: Totem hayvanların rehberliği
- **Bitki Bilgeliği**: Her bitkinin kendine özgü mesajı

### 🔥 Dört Element
1. **🌍 Toprak**: Kararlılık, bereket, maddi konular
2. **💧 Su**: Duygular, sezgiler, temizlik
3. **🔥 Ateş**: Tutku, enerji, dönüşüm
4. **💨 Hava**: Zihin, iletişim, değişim

## 🚀 Kurulum

### Gereksinimler

- Docker ve Docker Compose (önerilen)
- Python 3.8+ (manuel kurulum için)
- Google Gemini API Key
- Geçerli Bearer Token (Numina sistemi için)

## 🐳 Docker ile Çalıştırma

### 1. Proje klasörüne gidin
```bash
cd druid-fortune-project
```

### 2. Çevresel değişkenleri kontrol edin
`.env` dosyası:
```env
GOOGLE_API_KEY=your_actual_gemini_api_key_here
```

### 3. Docker container'ı başlatın
```bash
docker-compose up --build -d
```

### 4. Uygulamaya erişin
- **Frontend**: http://localhost:9120
- **API Dokumentasyonu**: http://localhost:9120/docs

## 🔧 Manuel Kurulum

### 1. Gerekli paketleri yükleyin
```bash
pip install -r requirements.txt
```

### 2. Çevresel değişkenleri ayarlayın
```bash
# Windows
set GOOGLE_API_KEY=your_api_key

# Linux/Mac
export GOOGLE_API_KEY=your_api_key
```

### 3. Sunucuyu başlatın
```bash
python server.py
```

## 🔐 Kimlik Doğrulama

Bu API, el falı projesi ile aynı middleware sistemi kullanır:

### 1. AuthMiddleware
Token doğrulama `https://numina.polo-plus.com/api/user` servisine karşı yapılır:

```http
GET https://numina.polo-plus.com/api/user
Authorization: Bearer YOUR_TOKEN_HERE
```

### 2. ServiceOrderMiddleware
- "Druid Falı" servisini bulur
- Kullanıcı için sipariş oluşturur
- Bakiye kontrolü yapar
- Conversation başlatır

## 📡 API Endpoints

### 1. Ana Sayfa
```http
GET /
```
**Response**:
```json
{
  "message": "Druid Fortune API is running - Welcome to Celtic Wisdom"
}
```

### 2. Druid Falı Okuma (Kimlik doğrulama gerekli)
```http
POST /fortune
Authorization: Bearer YOUR_TOKEN_HERE
Content-Type: multipart/form-data
```

**Parametreler**:
- `file`: Doğa fotoğrafı (bitki, ağaç, taş, manzara vb.)
- `conversation_id`: Opsiyonel konuşma takip kimliği
- `fortune_type`: Fal türü (nature, moon, elements, animals)

**Response**:
```json
{
  "fortune": "🌲 Druid Bilgeliği 🌲\n\nDoğa Size Şunu Söylüyor: ...",
  "success": true,
  "user_id": 123,
  "conversation_id": "conv_12345",
  "order_id": "order_67890",
  "element": "earth",
  "moon_phase": "waxing_gibbous",
  "totem_animal": "oak_tree"
}
```

### 3. Element Falı
```http
POST /element-fortune
Authorization: Bearer YOUR_TOKEN_HERE
```

**Parametreler**:
- Kullanıcının doğum tarihi ve saati (opsiyonel)

### 4. Ay Döngüsü Falı
```http
POST /moon-fortune
Authorization: Bearer YOUR_TOKEN_HERE
```

## 🍃 Druid Fal Türleri

### 1. 🌿 Doğa Falı (Nature Reading)
- Bitki ve ağaç fotoğrafı analizi
- Doğal formasyonların yorumlanması
- Mevsimsel enerji analizi

### 2. 🌙 Ay Döngüsü Falı (Moon Phase Reading)
- Mevcut ay fazına göre yorum
- Ay takvimi önerileri
- Döngüsel zaman bilgeliği

### 3. 🔥 Element Falı (Elemental Reading)
- 4 element dengesi analizi
- Kişisel element profili
- Enerji uyumu önerileri

### 4. 🐺 Totem Hayvan Falı (Spirit Animal Reading)
- Kişisel hayvan rehberi keşfi
- Hayvan sembolizmi yorumları
- Ruh hayvanı bağlantısı

### 5. 🌳 Ağaç Bilgeliği Falı (Tree Wisdom Reading)
- Kelt ağaç takvimi
- Ağaç karakteri analizi
- Doğum ağacı keşfi

## 📁 Dosya Yapısı

```
druid-fortune/
├── server.py              # FastAPI sunucusu (druid middleware)
├── druid_wisdom.py        # Druid fal algoritmaları
├── celtic_calendar.py     # Kelt takvimi ve ay döngüleri
├── Dockerfile             # Docker konfigürasyonu
├── docker-compose.yml     # Docker Compose konfigürasyonu
├── nginx.conf             # Nginx reverse proxy
├── requirements.txt       # Python bağımlılıkları
├── README.md              # Bu dosya
├── .env                   # Çevresel değişkenler
├── static/                # Frontend dosyaları
│   ├── index.html         # Ana sayfa (druid teması)
│   ├── style.css          # Druid temalı CSS
│   └── script.js          # JavaScript (druid özellikli)
├── assets/                # Druid görselleri
│   ├── celtic_symbols/    # Kelt sembolleri
│   ├── tree_images/       # Ağaç görselleri
│   └── nature_backgrounds/ # Doğa arkaplanları
└── logs/                  # Log dosyaları
    └── YYYY-MM-DD.log     # Günlük loglar
```

## 🛠 Teknolojiler

### Backend
- **FastAPI**: Modern, hızlı web framework
- **Google Gemini AI**: Doğa analizi ve druid yorumları
- **Pillow (PIL)**: Görsel işleme
- **python-dotenv**: Çevresel değişken yönetimi
- **httpx**: Async HTTP client

### Druid Özel Kütüphaneler
- **Celtic Calendar**: Kelt takvimi hesaplamaları
- **Moon Phase Calculator**: Ay döngüsü hesaplama
- **Elemental Analysis**: Element dengesi algoritması

### Frontend
- **HTML5**: Semantic markup (druid teması)
- **CSS3**: Kelt sanatı stillemesi
- **JavaScript**: Druid özellikli etkileşimler

## 💡 Kullanım

### Python ile API Kullanımı

```python
import requests

headers = {
    "Authorization": "Bearer YOUR_TOKEN_HERE"
}

# Doğa falı için
files = {
    "file": open("nature_photo.jpg", "rb")
}

data = {
    "conversation_id": "conv_12345",
    "fortune_type": "nature"
}

response = requests.post(
    "http://localhost:9114/fortune",
    headers=headers,
    files=files,
    data=data
)

result = response.json()
print("Druid Bilgeliği:", result["fortune"])
print("Element:", result["element"])
print("Totem:", result["totem_animal"])
```

### JavaScript ile

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('fortune_type', 'nature');

const response = await fetch('/fortune', {
    method: 'POST',
    headers: {
        'Authorization': 'Bearer YOUR_TOKEN_HERE'
    },
    body: formData
});

const result = await response.json();
console.log('Druid Fortune:', result.fortune);
console.log('Element:', result.element);
```

## 🌙 Kelt Takvimi

### Ağaç Ayları (Tree Months)
1. **🌿 Huş (Birch)**: 24 Aralık - 20 Ocak
2. **🌿 Çilek Ağacı (Rowan)**: 21 Ocak - 17 Şubat
3. **🌿 Dişbudak (Ash)**: 18 Şubat - 17 Mart
4. **🌿 Alıç (Alder)**: 18 Mart - 14 Nisan
5. **🌿 Söğüt (Willow)**: 15 Nisan - 12 Mayıs
6. **🌿 Alıç (Hawthorn)**: 13 Mayıs - 9 Haziran
7. **🌿 Meşe (Oak)**: 10 Haziran - 7 Temmuz
8. **🌿 Kutsal Ağaç (Holly)**: 8 Temmuz - 4 Ağustos
9. **🌿 Fındık (Hazel)**: 5 Ağustos - 1 Eylül
10. **🌿 Asma (Vine)**: 2 Eylül - 29 Eylül
11. **🌿 Sarmaşık (Ivy)**: 30 Eylül - 27 Ekim
12. **🌿 Kamış (Reed)**: 28 Ekim - 24 Kasım
13. **🌿 Mürver (Elder)**: 25 Kasım - 23 Aralık

## 📊 Logging

Druid falı özel log formatı:

```
2024-08-07 10:30:15,123 - DRUID - INFO - Nature reading requested for oak tree
2024-08-07 10:30:16,456 - CELTIC - INFO - Moon phase: Waxing Gibbous detected
2024-08-07 10:30:17,789 - WISDOM - INFO - Totem animal revealed: Wolf
```

## 🔧 Druid Konfigürasyonu

### Docker Konfigürasyonu
```yaml
version: '3.8'
services:
  druid-fortune:
    build: .
    ports:
      - "9114:9114"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - DRUID_WISDOM_LEVEL=advanced
```

### Druid AI Prompting
```python
druid_prompt = """
Sen antik Kelt druidisın. Doğa ile derin bağlantın var.
Bu görseli druid bilgeliği ile yorumla:
- Element analizi yap
- Doğanın mesajını çöz
- Kelt sembolleri ara
- Totem hayvan bul
- Ay döngüsü etkisini değerlendir
"""
```

## 🚨 Önemli Druid Notları

1. **Doğa Saygısı**: Tüm yorumlar doğaya saygı çerçevesinde
2. **Kelt Geleneği**: Antik bilgelik modern teknoloji ile buluşuyor
3. **Element Dengesi**: 4 element dengesine dikkat edilir
4. **Ay Döngüleri**: Ay fazları falları etkiler
5. **Mevsimsel Enerji**: Mevsimler falın gücünü belirler
6. **Totem Bağlantısı**: Her kişinin bir totem hayvanı vardır

## 🌿 Druid Etik Kuralları

- Doğaya zarar vermemek
- Sadece pozitif enerji yaymak
- Antik bilgeliği korumak
- Modern dünya ile dengelemek
- Herkesin kendi yolunu bulmasına yardım etmek

## 📝 Lisans

Bu proje Kelt druid geleneğine saygı çerçevesinde geliştirilmiştir. Doğa ve antik bilgelik koruma amaçlıdır.

---

**🌙 Druid Uyarısı**: Bu fal sadece eğlence ve kişisel gelişim amaçlıdır. Önemli kararlarda profesyonel danışmanlık alın.

**🌳 Doğa Sevgisi**: Doğayı koruyun ve saygı gösterin.

**🔮 Antik Bilgelik**: Kelt druid geleneğini yaşatın.

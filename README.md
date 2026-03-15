# VulnLab — Claude Code + Playwright MCP Güvenlik Test Projesi

> Kasıtlı güvenlik açıkları barındıran Flask uygulaması + Playwright MCP ile
> doğal dilde güvenlik testi yapma rehberi.

⚠️ **Bu uygulama KASITLI açıklar içerir. Sadece localhost'ta çalıştırın!**

---

## Hızlı Başlangıç (5 dakika)

### Gereksinimler

| Araç        | Minimum Versiyon | Kontrol Komutu        |
|-------------|------------------|-----------------------|
| Python      | 3.8+             | `python3 --version`   |
| Node.js     | 18+              | `node --version`      |
| Claude Code | Güncel           | `claude --version`    |
| pip         | —                | `pip --version`       |

### Adım 1 — Projeyi kur

```bash
# Repo'yu klonla veya dosyaları kopyala
cd vulnlab

# Python bağımlılıklarını yükle
pip install -r requirements.txt
```

### Adım 2 — Playwright MCP'yi kur

```bash
# Claude Code'a Playwright MCP sunucusunu ekle
claude mcp add playwright npx @playwright/mcp@latest

# Chromium tarayıcıyı yükle
npx playwright install chromium
```

### Adım 3 — Flask uygulamasını başlat

```bash
# Yeni bir terminal aç
python app.py
```

Tarayıcıda kontrol et: http://localhost:5000

### Adım 4 — Claude Code'u başlat ve test et

```bash
# Proje dizininde Claude Code'u başlat
cd vulnlab
claude
```

Claude Code'da ilk komutun:
```
Playwright MCP kullan. localhost:5000 adresine git ve
sayfanın ekran görüntüsünü al.
```

Eğer tarayıcı açılıp VulnLab ana sayfasını görüyorsan, her şey hazır!

---

## Proje Yapısı

```
vulnlab/
├── CLAUDE.md                      # Claude Code proje hafızası
├── README.md                      # Bu dosya
├── app.py                         # Flask uygulaması (7 kasıtlı açık)
├── playwright-security-tests.py   # Hazır test prompt'ları
├── requirements.txt               # Python bağımlılıkları
├── .mcp.json                      # Playwright MCP konfigürasyonu
├── .claude/
│   └── settings.json              # Hook'lar (tehlikeli komut engelleme)
├── findings/                      # Test sonuçları buraya kaydedilir
│   ├── screenshots/
│   └── security-report.md
└── vuln_app.db                    # SQLite veritabanı (otomatik oluşur)
```

---

## Kasıtlı Güvenlik Açıkları

| ID     | Açık Türü            | Endpoint       | OWASP          | Seviye   |
|--------|----------------------|----------------|----------------|----------|
| VULN-1 | Reflected XSS        | /search        | A03:2021 Inj.  | HIGH     |
| VULN-2 | SQL Injection        | /login         | A03:2021 Inj.  | CRITICAL |
| VULN-3 | IDOR                 | /profile/:id   | A01:2021 BAC   | HIGH     |
| VULN-4 | CSRF Eksikliği       | /transfer      | A01:2021 BAC   | HIGH     |
| VULN-5 | Hardcoded Secret     | Kaynak kod     | A02:2021 Crypt | MEDIUM   |
| VULN-6 | Verbose Errors       | /login         | A05:2021 Misc  | MEDIUM   |
| VULN-7 | Missing Headers      | Tüm sayfalar   | A05:2021 Misc  | MEDIUM   |
| BONUS  | API Data Exposure    | /api/users     | A02:2021 Crypt | CRITICAL |
| BONUS  | Debug Info Leak      | /api/debug     | A05:2021 Misc  | HIGH     |

---

## Test Kullanıcıları

| Kullanıcı | Şifre    | Rol   | Bakiye    |
|-----------|----------|-------|-----------|
| admin     | admin123 | admin | ₺50,000   |
| emre      | test123  | user  | ₺5,000    |
| ayse      | pass456  | user  | ₺3,000    |

---

## Test Akışı

### Aşama 1: Keşif (Reconnaissance)

Claude Code'da:
```
Playwright MCP kullan. localhost:5000'e git.
Tüm linkleri ve formları keşfet.
Hangi sayfalar var, hangi formlar input alıyor, hangi API
endpoint'leri mevcut — bir site haritası oluştur.
```

### Aşama 2: Açık Tespiti (Vulnerability Discovery)

`playwright-security-tests.py` dosyasındaki prompt'ları
sırayla Claude Code'a yapıştır. Her test için:

1. **XSS Testi** → /search sayfası
2. **SQLi Testi** → /login sayfası
3. **IDOR Testi** → /profile/:id sayfaları
4. **CSRF Testi** → /transfer sayfası
5. **API Testi** → /api/users ve /api/debug
6. **Header Testi** → Tüm sayfalar

### Aşama 3: Raporlama

```
Tüm bulguları kullanarak OWASP formatında bir güvenlik
değerlendirme raporu oluştur. Her bulgu için CVSS skoru,
reproduksiyon adımları ve düzeltme önerisi ekle.
Raporu findings/security-report.md olarak kaydet.
```

### Aşama 4: Düzeltme ve Doğrulama

Her açık için düzeltme kodu yaz, uygulamayı güncelle,
ve Playwright MCP ile tekrar test ederek açığın
kapatıldığını doğrula.

---

## Sık Karşılaşılan Sorunlar

### "Playwright MCP bağlanamıyor"
```bash
# MCP'nin kayıtlı olduğunu kontrol et
claude mcp list

# Yoksa tekrar ekle
claude mcp add playwright npx @playwright/mcp@latest
```

### "Claude Playwright'ı Bash ile çalıştırıyor"
İlk mesajında açıkça **"Playwright MCP kullan"** de.
Claude bazen MCP yerine Bash'e yönelir.

### "Tarayıcı açılmıyor"
```bash
# Chromium'un yüklü olduğunu kontrol et
npx playwright install chromium

# Linux'ta ek bağımlılıklar gerekebilir
npx playwright install-deps
```

### "Flask uygulaması çalışmıyor"
```bash
# Flask'ın yüklü olduğunu kontrol et
pip install flask

# Port 5000 meşgul olabilir (macOS'ta AirPlay)
python app.py  # port=5000 kullanıyor
# Alternatif: app.py'de port'u 5001 olarak değiştir
```

---

## Sonraki Adımlar

Bu projeyi tamamladıktan sonra:

1. **Kendi Flask uygulamanı test et** — Aynı Playwright MCP
   prompt'larını gerçek projelerde kullan
2. **OWASP WSTG RAG MCP'yi ekle** — Test metodolojilerini
   otomatik olarak Claude'a sağla
3. **CI/CD'ye entegre et** — GitHub Actions'da Playwright
   testlerini otomatik çalıştır
4. **Ekibinle paylaş** — Skills ve hook'ları repo'ya commit et

---

## Lisans

Bu proje sadece eğitim amaçlıdır.
Gerçek uygulamalara saldırı amaçlı kullanmayın.

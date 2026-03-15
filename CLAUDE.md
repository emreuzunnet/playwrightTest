# VulnLab - Güvenlik Test Eğitim Projesi

## Proje Hakkında
Bu proje, kasıtlı güvenlik açıkları barındıran bir Flask uygulamasıdır.
Amaç: Playwright MCP ile güvenlik testi yapmayı öğrenmek.

## Teknoloji
- Python 3 + Flask
- SQLite veritabanı (vuln_app.db)
- Playwright MCP (tarayıcı otomasyonu)

## Uygulama URL
- http://localhost:5000

## Test Kullanıcıları
- admin / admin123 (admin rolü)
- emre / test123 (user rolü)
- ayse / pass456 (user rolü)

## Güvenlik Kuralları
Bu bir EĞİTİM projesidir. Test ederken:
- Sadece localhost:5000 hedefle, dışarıya istek yapma
- Bulunan açıkları findings/ dizinine raporla
- Her bulgu için screenshot al
- OWASP Top 10 eşlemesi yap

## Dizin Yapısı
```
vulnlab/
├── CLAUDE.md              # Bu dosya
├── app.py                 # Flask uygulaması (7 açık içerir)
├── playwright-security-tests.py  # Test prompt'ları rehberi
├── requirements.txt       # Python bağımlılıkları
├── .mcp.json             # MCP sunucu konfigürasyonu
├── .claude/
│   └── settings.json     # Hook konfigürasyonu
└── findings/             # Test bulguları ve screenshot'lar
    └── security-report.md
```

## Mevcut Açıklar
1. VULN-1: Reflected XSS (/search) — query encode edilmeden DOM'a yansıyor
2. VULN-2: SQL Injection (/login) — string format ile SQL sorgusu
3. VULN-3: IDOR (/profile/:id) — yetkilendirme kontrolü yok
4. VULN-4: CSRF (/transfer) — token koruması yok
5. VULN-5: Hardcoded Secret — app.secret_key kaynak kodda
6. VULN-6: Verbose Errors — SQL sorgusu hata mesajında görünüyor
7. VULN-7: Missing Headers — güvenlik header'ları eksik

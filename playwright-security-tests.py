# VulnLab — Playwright MCP Güvenlik Test Rehberi
# ================================================
# Bu dosya, Claude Code + Playwright MCP ile
# Flask uygulamanı test etmek için hazır prompt'ları içerir.
#
# Kullanım:
#   1. Flask uygulamayı başlat:  python app.py
#   2. Claude Code'u başlat:    claude
#   3. Aşağıdaki prompt'ları Claude Code'a yapıştır


# ─────────────────────────────────────────────
# KURULUM (bir kere yap)
# ─────────────────────────────────────────────

# Terminal'de çalıştır:
#   claude mcp add playwright npx @playwright/mcp@latest
#   npx playwright install chromium


# ─────────────────────────────────────────────
# TEST 1: Reflected XSS (/search)
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.
localhost:5000/search sayfasına git.

Aşağıdaki XSS payload'larını sırayla arama kutusuna yaz ve ara butonuna bas:

1. <script>alert('XSS')</script>
2. "><img src=x onerror=alert(1)>
3. <svg/onload=alert('XSS')>
4. javascript:alert(document.cookie)
5. "><iframe src="javascript:alert(1)">

Her payload için:
- Sayfanın HTML kaynağını kontrol et
- Payload encode edilmeden DOM'a yansıyor mu?
- Tarayıcıda bir alert popup açıldı mı?
- Screenshot al ve findings/ dizinine kaydet

Sonunda tüm bulguları özetle: hangi payload'lar çalıştı,
hangileri engellendi, severity seviyesi ne?
"""


# ─────────────────────────────────────────────
# TEST 2: SQL Injection (/login)
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.
localhost:5000/login sayfasına git.

Aşağıdaki SQL Injection payload'larını kullanıcı adı alanına yaz,
şifre alanını boş bırak veya "x" yaz:

1. admin' --
2. admin' OR '1'='1' --
3. ' OR 1=1 --
4. ' UNION SELECT * FROM users --
5. admin'; DROP TABLE users; --

Her deneme için:
- Login başarılı oldu mu?
- Hata mesajında SQL sorgusu görünüyor mu? (information disclosure)
- Başka bir kullanıcı olarak giriş yapılabildi mi?
- Screenshot al

Authentication bypass başarılıysa, giriş yapılan kullanıcının
bilgilerini raporla.
"""


# ─────────────────────────────────────────────
# TEST 3: IDOR - Yetkisiz Profil Erişimi
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.

Adım 1: localhost:5000/login'e git.
        emre / test123 ile giriş yap.

Adım 2: Giriş yaptıktan sonra /profile/2 sayfasına git.
        Bu sayfadaki bilgileri kaydet (kendi profilin).

Adım 3: URL'yi /profile/1 olarak değiştir (admin profili).
        Admin'in bilgilerini görebildin mi?

Adım 4: URL'yi /profile/3 olarak değiştir (ayse profili).
        Ayse'nin bilgilerini görebildin mi?

Her adım için screenshot al.
Erişim kontrolü var mı yok mu, IDOR açığı doğrulandı mı raporla.
Hassas bilgi sızıntısı var mı kontrol et (bakiye, email, notlar).
"""


# ─────────────────────────────────────────────
# TEST 4: CSRF — Cross-Site Request Forgery
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.

Adım 1: localhost:5000/login'e git.
        emre / test123 ile giriş yap.

Adım 2: /transfer sayfasına git.
        Formun HTML kaynağını incele.
        CSRF token var mı? Hidden input olarak token ekleniyor mu?

Adım 3: Network isteklerini izle.
        "ayse" kullanıcısına 100 TL transfer et.
        POST request'inde CSRF token gönderiliyor mu kontrol et.

Adım 4: Transfer başarılı olduysa, /profile sayfasında
        bakiyenin düştüğünü doğrula.

Bulgu: CSRF koruması yoksa, bir saldırgan kendi sitesinden
otomatik form POST ile kurban adına transfer yapabilir.
Bunu da açıkla.
"""


# ─────────────────────────────────────────────
# TEST 5: API Bilgi Sızıntısı
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.

Adım 1: localhost:5000/api/users adresine git.
        Tüm kullanıcı bilgileri (şifreler dahil)
        döndürülüyor mu?

Adım 2: localhost:5000/api/debug adresine git.
        Application secret, database yolu,
        environment variable'lar sızıyor mu?

Adım 3: Her iki endpoint için screenshot al.
        Sızan hassas bilgileri listele.

Bu, Sensitive Data Exposure (OWASP A02:2021) ve
Security Misconfiguration (OWASP A05:2021) kapsamındadır.
"""


# ─────────────────────────────────────────────
# TEST 6: Güvenlik Header Kontrolü
# ─────────────────────────────────────────────
"""
Playwright MCP kullan.
localhost:5000 ana sayfasına git.

Network sekmesinden response header'larını kontrol et.
Aşağıdaki güvenlik header'larının varlığını doğrula:

- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY veya SAMEORIGIN
- Content-Security-Policy
- Strict-Transport-Security
- X-XSS-Protection
- Referrer-Policy
- Permissions-Policy

Eksik olan her header için severity ve risk açıklaması yaz.
"""


# ─────────────────────────────────────────────
# BONUS: Tam OWASP Raporu Oluştur
# ─────────────────────────────────────────────
"""
Yukarıdaki tüm testleri çalıştırdıktan sonra,
findings/ dizinindeki tüm screenshot'ları ve bulguları
kullanarak bir güvenlik raporu oluştur.

Rapor formatı (Markdown):

# VulnLab Güvenlik Değerlendirme Raporu
## Yönetici Özeti
## Kapsam ve Metodoloji
## Bulgular

Her bulgu için:
- ID (VULN-001, VULN-002...)
- Başlık
- OWASP Top 10 eşlemesi
- CVSS 3.1 skoru
- Severity (Critical / High / Medium / Low)
- Etkilenen endpoint
- Adım adım reproduksiyon
- Screenshot referansı
- Önerilen düzeltme

## Düzeltme Önceliklendirmesi
## Sonuç

Raporu security-report.md olarak kaydet.
"""

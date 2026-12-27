# Yarı Zamanlı Çalışmanın Üniversite Öğrencilerinin Akademik Başarısı ve Derse Devamıyla İlişkisi

**Araştırma Yöntem ve Teknikleri, 2026–2027 Güz** · Marmara Üniversitesi, Bilgisayar Programcılığı
**Hazırlayan:** Eren Yeşilcan (360125504)

[![Testler](https://github.com/erenyesilcan/arastirma-projesi/actions/workflows/testler.yml/badge.svg)](https://github.com/erenyesilcan/arastirma-projesi/actions/workflows/testler.yml)
[![Colab'da aç](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/erenyesilcan/arastirma-projesi/blob/main/notebooks/analiz.ipynb)

Bu depo, açık bir veri setiyle yürütülen ikincil veri analizinin **çalıştırılabilir Python paketini**, **PyTest testlerini**, **Colab notebook'unu**, UML diyagramlarını ve makale çıktılarını içerir.

## Araştırma sorusu ve hipotezler
**Problem:** Üniversite öğrencilerinin ek bir işte çalışma durumu ile akademik başarıları ve derse devamları arasında ilişki var mıdır?

| Kod | H₁ (araştırma hipotezi) | Test |
|---|---|---|
| H_a | Çalışan ve çalışmayan öğrencilerin kümülatif GNO'su farklıdır | Mann–Whitney U |
| H_b | Dönem sonu ders notları farklıdır | Mann–Whitney U (+ Welch t) |
| H_c | Derse devam çalışma durumuna göre farklılaşır | Fisher kesin testi |
| H_d | Ders çalışma süresi ve derse devam GNO ile ilişkilidir | Spearman ρ |

Anlamlılık düzeyi α = 0,05 (çift yönlü). Ders duyurusu (26.10.2026) gereği katılımcılardan veri toplanmamış, proje açık veriyle yürütülmüştür.

## Veri seti
| | |
|---|---|
| Ad | Higher Education Students Performance Evaluation (UCI ML Repository, ID 856) |
| DOI | https://doi.org/10.24432/C51G82 |
| Oluşturanlar | Nevriye Yılmaz, Boran Şekeroğlu |
| Lisans | CC BY 4.0 |
| Boyut | 145 öğrenci × 33 sütun, eksik değer yok |
| Kişisel veri | Yok (`STUDENT ID` yalnızca sıra numarası) |

Ham dosya `data/higher_education_students_performance.csv` değiştirilmeden saklanır. Kodların anlamı için `data/VERI_SOZLUGU.md` dosyasına bakın.

## Kurulum
Python 3.12 veya üstü gerekir (sabitlenen NumPy ve SciPy sürümleri 3.12 ister).
```bash
git clone https://github.com/erenyesilcan/arastirma-projesi.git
cd arastirma-projesi
pip install -r requirements.txt
```

## Çalıştırma
```bash
PYTHONPATH=src python -m calisma_basari                    # sonuçlar outputs/ klasörüne
PYTHONPATH=src python -m calisma_basari --cikti sonuclar   # farklı klasör
PYTHONPATH=src python -m calisma_basari --veri baska.csv   # farklı CSV (aynı sütun yapısı)
```
Windows PowerShell'de: `$env:PYTHONPATH="src"; python -m calisma_basari`.
Alternatif olarak `pip install -e .` ile kurup `calisma-basari` komutunu kullanabilirsiniz.

**Örnek çıktı**
```
Öğrenci sayısı: 145 · ek işte çalışan: 49 (%33.8)
  H_a: Kümülatif GNO                            Mann–Whitney U           p = 0.6899  → H₀ reddedilemedi
  H_b: Dönem sonu ders notu                     Mann–Whitney U           p = 0.0514  → H₀ reddedilemedi
  H_c: Derse devam × çalışma                    Fisher kesin testi (2×2) p = 0.8385  → H₀ reddedilemedi
  H_d: Haftalık ders çalışma × GNO              Spearman ρ               p = 0.5804  → H₀ reddedilemedi
  H_d: Her zaman devam × GNO                    Spearman ρ               p = 0.0308  → H₀ reddedildi
  Ek: Ders çalışma süresi × çalışma durumu      Mann–Whitney U           p = 0.2628  → H₀ reddedilemedi
Ders kontrolü (ders notu): 9/9 derste çalışanların ortalaması düşük · van Elteren p = 0.027 · permütasyon p = 0.06
Karar ağacı %49.7 · temel model %55.2
```
Üretilen dosyalar: `outputs/tables/*.csv` (betimsel özet, yüzde tabloları, hipotez testleri), `outputs/figures/*.png` (Şekil 1–4), `outputs/sonuc.json`.

## Testler
```bash
pytest                                         # 29 test durumu
pytest --cov=calisma_basari --cov-report=term  # kod kapsamı (%99 satır kapsamı)
pytest --html=docs/test/pytest_raporu.html --self-contained-html
```
Testler her `push` işleminde **GitHub Actions** ile otomatik çalışır (`.github/workflows/testler.yml`).

| ID | Senaryo | Teknik / seviye |
|---|---|---|
| TC01 | Çalışma durumu kodlaması (Evet→1, Hayır→0) | Kara kutu · eşdeğer bölümleme |
| TC02 | GNO ≥ 3.00 sınırı (kod 3 → 0, kod 4 → 1) | Kara kutu · sınır değer analizi |
| TC03 | Aralık dışı kodların reddi, geçerli sınırların kabulü | Kara kutu · geçersiz bölmeler |
| TC04 | `karar()` fonksiyonunun bütün dalları, p = 0,05 sınırı | Beyaz kutu · dal kapsamı |
| TC05 | Rank-biserial etki büyüklüğü, aynı gruplarda p = 1 | Birim |
| TC06 | Okuma → doğrulama → kodlama gerçek veride | Entegrasyon |
| TC07 | Makalede raporlanan test, tablo ve model sayıları | Regresyon |
| TC08 | `python -m calisma_basari` uçtan uca, hatalı girdi | Sistem |
| TC09 | Boş tablo, eksik değer, eksik sütun, olmayan dosya | Deneyim tabanlı · hata tahmini |
| TC10 | Fisher testi için 2×2 tablo koşulu | Birim |

HTML test raporu: `docs/test/pytest_raporu.html` · kapsam raporu: `docs/test/kapsam/index.html`.

## Klasör yapısı
```
├── src/calisma_basari/       paket: veri.py, istatistik.py, grafikler.py, __main__.py (CLI)
├── tests/                    PyTest testleri (TC01–TC10)
├── notebooks/analiz.ipynb    Colab notebook'u (analiz + paket + testler)
├── data/                     ham veri + veri sözlüğü
├── outputs/                  tablolar, şekiller, sonuc.json
├── docs/uml/                 Use Case, Class, Activity (.puml + .png)
├── docs/test/                PyTest HTML raporu ve kapsam raporu
├── docs/ekran_goruntuleri/   GitHub ve Colab ekran görüntüleri
├── makale/                   IEEE bildirisi (LaTeX kaynakları + PDF)
├── rapor/                    vize raporu
├── .github/workflows/        GitHub Actions
├── requirements.txt · pyproject.toml · LICENSE · THIRD_PARTY_NOTICES.md
```

## Kullanılan kütüphaneler
pandas, NumPy, SciPy (istatistiksel testler), Matplotlib (grafikler), scikit-learn (karar ağacı), pytest, pytest-cov, pytest-html. Sürümler `requirements.txt` içinde sabitlenmiştir, lisanslar `THIRD_PARTY_NOTICES.md` dosyasındadır.

## Özet bulgular
- Öğrencilerin %33,8'i ek bir işte çalışıyor.
- Kümülatif GNO'da çalışan ve çalışmayanlar arasında fark yok (p = 0,690).
- Dönem sonu ders notunda çalışanlar aleyhine sınırda bir eğilim var (p = 0,051). Ders tabaka olarak kontrol edildiğinde eğilim kaybolmuyor: dokuz dersin dokuzunda da çalışanların ortalaması daha düşük, p yönteme göre 0,03 (van Elteren) ile 0,06 (ders içi permütasyon) arasında. Yalnızca Ders 1 içinde fark aynı yönde ama anlamlı değil (n = 66, p = 0,234). Kesin sonuç sayılmamalı, daha büyük veriyle doğrulanmalıdır.
- Derse her zaman devam etmek GNO ile zayıf ama anlamlı biçimde ilişkili (ρ = 0,179, p = 0,031).
- Kesitsel veri olduğu için bulgular neden-sonuç ilişkisi göstermez.

## Lisans
Kaynak kod MIT lisanslıdır (`LICENSE`). Veri seti CC BY 4.0 lisanslıdır ve kaynağı gösterilerek paylaşılır.

## Yapay zekâ kullanımı
Kod taslakları, test senaryoları, UML diyagramlarının PlantUML kodu, makale metninin taslağı ve düzenlenmesi ile sunum videosunun anlatım metni için Claude (Anthropic) yapay zekâ asistanından yardım alınmıştır. Bütün kaynaklar özgün yayın sayfalarından doğrulanmış, bütün sayısal sonuçlar bu depodaki kod ve testlerle yeniden üretilebilir durumdadır.

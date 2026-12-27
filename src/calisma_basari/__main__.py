"""Komut satırı: bütün analizi çalıştırır ve sonuçları outputs/ klasörüne yazar.

Kullanım:
    python -m calisma_basari                 # varsayılan veri ve outputs/ klasörü
    python -m calisma_basari --veri X.csv --cikti sonuc_klasoru
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .grafikler import devam_ve_calisma, grup_cubuk
from .istatistik import (betimsel_ozet, ders_ici_kontrol, ders_tabakali_kontrol, karar_agaci_cv, tum_testler,
                          yuzde_tablo)
from .veri import ETIKET_CALISMA, ETIKET_DEVAM, ETIKET_GNO, ETIKET_NOT, hazirla

BEKLENEN_DOSYALAR = [
    "tables/betimsel_ozet.csv", "tables/hipotez_testleri.csv", "tables/yuzde_kum_gno.csv",
    "tables/yuzde_not.csv", "tables/yuzde_devam.csv", "tables/yuzde_haftalik_calisma.csv",
    "figures/sekil1_gno_dagilimi.png", "figures/sekil2_ders_notu_dagilimi.png",
    "figures/sekil3_4_devam_calisma_suresi.png", "sonuc.json",
]


def calistir(veri_yolu=None, cikti="outputs") -> dict:
    cikti = Path(cikti)
    (cikti / "tables").mkdir(parents=True, exist_ok=True)
    (cikti / "figures").mkdir(parents=True, exist_ok=True)

    veri = hazirla(veri_yolu)
    betimsel_ozet(veri).to_csv(cikti / "tables/betimsel_ozet.csv", encoding="utf-8-sig")
    tablolar = {
        "kum_gno": yuzde_tablo(veri, "kum_gno", ETIKET_GNO),
        "not": yuzde_tablo(veri, "not_kodu", ETIKET_NOT),
        "devam": yuzde_tablo(veri, "devam", ETIKET_DEVAM),
        "haftalik_calisma": yuzde_tablo(veri, "haftalik_calisma", ETIKET_CALISMA),
    }
    for ad, t in tablolar.items():
        t.to_csv(cikti / f"tables/yuzde_{ad}.csv", encoding="utf-8-sig")

    testler = tum_testler(veri)
    testler.to_csv(cikti / "tables/hipotez_testleri.csv", index=False, encoding="utf-8-sig")

    grup_cubuk(tablolar["kum_gno"], "Şekil 1. Çalışma durumuna göre kümülatif not ortalaması dağılımı",
               "Son dönem kümülatif GNO (/4.00)", cikti / "figures/sekil1_gno_dagilimi.png")
    grup_cubuk(tablolar["not"], "Şekil 2. Çalışma durumuna göre dönem sonu ders notu dağılımı",
               "Dönem sonu harf notu", cikti / "figures/sekil2_ders_notu_dagilimi.png")
    devam_ve_calisma(veri, tablolar["devam"], cikti / "figures/sekil3_4_devam_calisma_suresi.png")

    n, n_cal = len(veri), int(veri["calisiyor"].sum())
    rapor = {
        "surum": __version__,
        "veri_kaynagi": "UCI Higher Education Students Performance Evaluation, DOI 10.24432/C51G82, CC BY 4.0",
        "n": n, "calisan": n_cal, "calisan_oran": round(n_cal / n, 4),
        "testler": testler.to_dict(orient="records"),
        "ders_ici_kontrol": ders_ici_kontrol(veri, 1),
        "ders_tabakali_kontrol": ders_tabakali_kontrol(veri),
        "makine_ogrenmesi": karar_agaci_cv(veri),
    }
    (cikti / "sonuc.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    return rapor


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="calisma_basari", description="Yarı zamanlı çalışma ve akademik başarı analizi")
    p.add_argument("--veri", default=None, help="CSV dosyası (varsayılan: data/ içindeki UCI verisi)")
    p.add_argument("--cikti", default="outputs", help="Sonuçların yazılacağı klasör")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)
    try:
        r = calistir(a.veri, a.cikti)
    except (FileNotFoundError, ValueError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1
    print(f"Öğrenci sayısı: {r['n']} · ek işte çalışan: {r['calisan']} (%{100 * r['calisan_oran']:.1f})")
    for t in r["testler"]:
        print(f"  {t['hipotez']:<45} {t['test']:<24} p = {t['p']:.4f}  → {t['karar']}")
    k = r["ders_tabakali_kontrol"]
    print(f"Ders kontrolü (ders notu): {k['calisan_ort_dusuk_ders']}/{k['ders_sayisi']} derste çalışanların ortalaması düşük · "
          f"van Elteren p = {k['van_elteren_p']:.3f} · permütasyon p = {k['permutasyon_p']:.2f}")
    m = r["makine_ogrenmesi"]
    print(f"Karar ağacı %{100 * m['agac_dogruluk']:.1f} · temel model %{100 * m['temel_dogruluk']:.1f}")
    print(f"Sonuçlar: {Path(a.cikti).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

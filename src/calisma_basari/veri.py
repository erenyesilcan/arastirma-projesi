"""Veri okuma, doğrulama ve yeniden kodlama."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

VARSAYILAN_CSV = Path(__file__).resolve().parents[2] / "data" / "higher_education_students_performance.csv"

# Ham sütun kodu -> analizde kullanılan ad
SUTUN_ADLARI = {
    "STUDENT ID": "ogrenci_no",
    "1": "yas_grubu",
    "2": "cinsiyet",
    "5": "ek_is",
    "17": "haftalik_calisma",
    "22": "devam",
    "29": "kum_gno",
    "30": "beklenen_gno",
    "COURSE ID": "ders",
    "GRADE": "not_kodu",
}

# Değişkenlerin geçerli kod aralıkları (UCI değişken tablosu)
GECERLI_ARALIK = {
    "ek_is": (1, 2),
    "haftalik_calisma": (1, 5),
    "devam": (1, 3),
    "kum_gno": (1, 5),
    "not_kodu": (0, 7),
}

ETIKET_GNO = {1: "<2.00", 2: "2.00–2.49", 3: "2.50–2.99", 4: "3.00–3.49", 5: ">3.49"}
ETIKET_CALISMA = {1: "Hiç", 2: "<5 sa", 3: "6–10 sa", 4: "11–20 sa", 5: ">20 sa"}
ETIKET_DEVAM = {1: "Her zaman", 2: "Bazen", 3: "Hiç"}
ETIKET_NOT = {0: "FF", 1: "DD", 2: "DC", 3: "CC", 4: "CB", 5: "BB", 6: "BA", 7: "AA"}


def veri_yukle(yol: str | Path | None = None) -> pd.DataFrame:
    """Ham CSV dosyasını okur ve yalnızca analizde kullanılan sütunları döndürür."""
    yol = Path(yol) if yol is not None else VARSAYILAN_CSV
    if not yol.is_file():
        raise FileNotFoundError(f"Veri dosyası bulunamadı: {yol}")
    ham = pd.read_csv(yol, encoding="utf-8-sig")
    eksik = [s for s in SUTUN_ADLARI if s not in ham.columns]
    if eksik:
        raise ValueError(f"CSV dosyasında beklenen sütunlar yok: {eksik}")
    return ham.rename(columns=SUTUN_ADLARI)[list(SUTUN_ADLARI.values())].copy()


def dogrula(veri: pd.DataFrame) -> pd.DataFrame:
    """Boş tablo, eksik değer ve aralık dışı kodları denetler; sorun yoksa tabloyu aynen döndürür."""
    if veri.empty:
        raise ValueError("Veri tablosu boş.")
    for sutun, (alt, ust) in GECERLI_ARALIK.items():
        if sutun not in veri.columns:
            raise ValueError(f"Eksik sütun: {sutun}")
        if veri[sutun].isna().any():
            raise ValueError(f"{sutun} sütununda eksik değer var.")
        disarida = ~veri[sutun].between(alt, ust)
        if disarida.any():
            raise ValueError(f"{sutun} sütununda {alt}–{ust} aralığı dışında {int(disarida.sum())} değer var.")
    return veri


def yeniden_kodla(veri: pd.DataFrame) -> pd.DataFrame:
    """Analiz için türetilmiş değişkenleri ekler."""
    v = veri.copy()
    v["calisma_durumu"] = np.where(v["ek_is"] == 1, "Çalışıyor", "Çalışmıyor")
    v["calisiyor"] = (v["ek_is"] == 1).astype(int)
    v["derse_her_zaman"] = (v["devam"] == 1).astype(int)
    v["gno_3_ustu"] = (v["kum_gno"] >= 4).astype(int)  # 4 = 3.00–3.49 aralığı
    return v


def hazirla(yol: str | Path | None = None) -> pd.DataFrame:
    """Okuma → doğrulama → yeniden kodlama adımlarını birlikte çalıştırır."""
    return yeniden_kodla(dogrula(veri_yukle(yol)))

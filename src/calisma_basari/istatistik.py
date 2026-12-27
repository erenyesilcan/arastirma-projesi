"""Betimsel istatistik ve hipotez testleri."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

ALFA = 0.05


def karar(p: float, alfa: float = ALFA) -> str:
    """p değerine göre sıfır hipotezi kararı (çift yönlü, p < alfa)."""
    if not 0 <= p <= 1:
        raise ValueError("p değeri 0 ile 1 arasında olmalıdır.")
    return "H₀ reddedildi" if p < alfa else "H₀ reddedilemedi"


def rank_biserial(u: float, n1: int, n2: int) -> float:
    """Mann–Whitney U istatistiğinden rank-biserial etki büyüklüğü."""
    if n1 <= 0 or n2 <= 0:
        raise ValueError("Grup büyüklükleri pozitif olmalıdır.")
    return 1 - 2 * u / (n1 * n2)


def betimsel_ozet(veri: pd.DataFrame) -> pd.DataFrame:
    return (veri.groupby("calisma_durumu")
            .agg(n=("ogrenci_no", "size"),
                 kum_gno_kod_ort=("kum_gno", "mean"), kum_gno_medyan=("kum_gno", "median"),
                 not_kod_ort=("not_kodu", "mean"), not_medyan=("not_kodu", "median"),
                 haftalik_calisma_ort=("haftalik_calisma", "mean"),
                 her_zaman_devam_oran=("derse_her_zaman", "mean"),
                 gno_3_ustu_oran=("gno_3_ustu", "mean"))
            .round(3))


def yuzde_tablo(veri: pd.DataFrame, sutun: str, etiket: dict) -> pd.DataFrame:
    t = pd.crosstab(veri[sutun].map(etiket), veri["calisma_durumu"], normalize="columns").mul(100).round(1)
    return t.reindex([etiket[k] for k in sorted(etiket) if etiket[k] in t.index])


def iki_grup(veri: pd.DataFrame, sutun: str, hipotez: str) -> dict:
    """Çalışan ve çalışmayan öğrencileri Mann–Whitney U ile karşılaştırır (Welch t destekleyici)."""
    cal = veri.loc[veri["calisiyor"] == 1, sutun]
    cmy = veri.loc[veri["calisiyor"] == 0, sutun]
    u = stats.mannwhitneyu(cal, cmy, alternative="two-sided")
    t = stats.ttest_ind(cal, cmy, equal_var=False)
    r = rank_biserial(float(u.statistic), len(cal), len(cmy))
    return {"hipotez": hipotez, "test": "Mann–Whitney U", "istatistik": round(float(u.statistic), 1),
            "p": round(float(u.pvalue), 4), "etki": f"r_rb = {r:.3f}",
            "ek_bilgi": f"Welch t = {t.statistic:.2f}, p = {t.pvalue:.4f}; ort. çalışan {cal.mean():.2f} / çalışmayan {cmy.mean():.2f}",
            "karar": karar(float(u.pvalue))}


def devam_fisher(veri: pd.DataFrame) -> dict:
    tablo = pd.crosstab(veri["calisma_durumu"], veri["devam"])
    if tablo.shape != (2, 2):
        raise ValueError(f"Fisher kesin testi 2×2 tablo gerektirir, tablo boyutu {tablo.shape}.")
    odds, p = stats.fisher_exact(tablo.values)
    return {"hipotez": "H_c: Derse devam × çalışma", "test": "Fisher kesin testi (2×2)",
            "istatistik": round(float(odds), 3), "p": round(float(p), 4), "etki": f"OR = {odds:.2f}",
            "ek_bilgi": "Veride 'hiç devam etmeyen' öğrenci yok; tablo 2×2", "karar": karar(float(p))}


def spearman(veri: pd.DataFrame, x: str, y: str, hipotez: str) -> dict:
    r = stats.spearmanr(veri[x], veri[y])
    return {"hipotez": hipotez, "test": "Spearman ρ", "istatistik": round(float(r.statistic), 3),
            "p": round(float(r.pvalue), 4), "etki": f"ρ = {r.statistic:.3f}", "ek_bilgi": "",
            "karar": karar(float(r.pvalue))}


def tum_testler(veri: pd.DataFrame) -> pd.DataFrame:
    sonuc = [
        iki_grup(veri, "kum_gno", "H_a: Kümülatif GNO"),
        iki_grup(veri, "not_kodu", "H_b: Dönem sonu ders notu"),
        devam_fisher(veri),
        spearman(veri, "haftalik_calisma", "kum_gno", "H_d: Haftalık ders çalışma × GNO"),
        spearman(veri, "derse_her_zaman", "kum_gno", "H_d: Her zaman devam × GNO"),
        iki_grup(veri, "haftalik_calisma", "Ek: Ders çalışma süresi × çalışma durumu"),
    ]
    return pd.DataFrame(sonuc)


def ders_ici_kontrol(veri: pd.DataFrame, ders: int = 1) -> dict:
    """Karıştırıcı kontrolü: tek bir ders içinde dönem sonu notlarını karşılaştırır."""
    d = veri[veri["ders"] == ders]
    cal, cmy = d.loc[d.calisiyor == 1, "not_kodu"], d.loc[d.calisiyor == 0, "not_kodu"]
    u = stats.mannwhitneyu(cal, cmy, alternative="two-sided")
    return {"ders": ders, "n": int(len(d)), "calisan": int(len(cal)),
            "ort_calisan": round(float(cal.mean()), 2), "ort_calismayan": round(float(cmy.mean()), 2),
            "p": round(float(u.pvalue), 4)}


def ders_tabakali_kontrol(veri: pd.DataFrame, sutun: str = "not_kodu", tekrar: int = 20000, tohum: int = 42) -> dict:
    """Karıştırıcı kontrolü: bütün dersleri tabaka alıp çalışan/çalışmayan farkını yalnızca ders içinde sınar.

    İki yöntem: van Elteren testi (tabakalı Mann–Whitney, ağırlık 1/(N+1)) ve ders içi permütasyon testi
    (ders sabit etkisiyle aynı ağırlıkta, n1·n0/N, ortalama farkı).
    """
    rng = np.random.default_rng(tohum)
    pay = varyans = fark = agirlik = 0.0
    benzetim, dusuk, dersler = np.zeros(tekrar), 0, 0
    for _, d in veri.groupby("ders"):
        y, c = d[sutun].to_numpy(float), d["calisiyor"].to_numpy() == 1
        n, n1 = len(y), int(c.sum())
        n0 = n - n1
        if n1 == 0 or n0 == 0:      # ders içinde karşılaştırma yapılamaz
            continue
        r = stats.rankdata(y)
        pay += (r[c].sum() - n1 * (n + 1) / 2) / (n + 1)
        varyans += n1 * n0 / (n * (n - 1)) * ((r - (n + 1) / 2) ** 2).sum() / (n + 1) ** 2
        ders_farki, w = y[c].mean() - y[~c].mean(), n1 * n0 / n
        fark, agirlik = fark + w * ders_farki, agirlik + w
        secim = np.argsort(rng.random((tekrar, n)), axis=1)[:, :n1]     # ders içinde rastgele "çalışan" ata
        toplam = y[secim].sum(axis=1)
        benzetim += w * (toplam / n1 - (y.sum() - toplam) / n0)
        dersler, dusuk = dersler + 1, dusuk + int(ders_farki < 0)
    z = pay / np.sqrt(varyans)
    p_perm = (1 + int((np.abs(benzetim) >= abs(fark) - 1e-9).sum())) / (tekrar + 1)
    return {"ders_sayisi": dersler, "calisan_ort_dusuk_ders": dusuk, "van_elteren_z": round(float(z), 2),
            "van_elteren_p": round(float(2 * stats.norm.sf(abs(z))), 4),
            "ders_ici_fark": round(float(fark / agirlik), 2), "permutasyon_p": round(float(p_perm), 3)}


def karar_agaci_cv(veri: pd.DataFrame, tohum: int = 42) -> dict:
    """7. hafta uygulaması: karar ağacını çoğunluk sınıfı temel modeliyle karşılaştırır."""
    from sklearn.dummy import DummyClassifier
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    from sklearn.tree import DecisionTreeClassifier

    X = veri[["calisiyor", "haftalik_calisma", "derse_her_zaman"]]
    y = veri["gno_3_ustu"]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=tohum)
    agac = cross_val_score(DecisionTreeClassifier(max_depth=3, random_state=tohum), X, y, cv=cv)
    temel = cross_val_score(DummyClassifier(strategy="most_frequent"), X, y, cv=cv)
    return {"agac_dogruluk": round(float(np.mean(agac)), 4), "agac_std": round(float(np.std(agac)), 4),
            "temel_dogruluk": round(float(np.mean(temel)), 4)}

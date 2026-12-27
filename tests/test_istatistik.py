"""İstatistik katmanı testleri (beyaz kutu, birim, regresyon)."""
import pandas as pd
import pytest

from calisma_basari.istatistik import (betimsel_ozet, ders_ici_kontrol, ders_tabakali_kontrol, devam_fisher, iki_grup,
                                       karar, karar_agaci_cv, rank_biserial, tum_testler, yuzde_tablo)
from calisma_basari.veri import ETIKET_NOT, hazirla


@pytest.fixture(scope="module")
def veri():
    return hazirla()


@pytest.mark.parametrize("p, beklenen", [(0.031, "H₀ reddedildi"), (0.69, "H₀ reddedilemedi"),
                                         (0.05, "H₀ reddedilemedi"), (0.0499, "H₀ reddedildi")])
def test_tc04_karar_dal_kapsami(p, beklenen):
    """TC04 · Beyaz kutu, dal kapsamı: p < α dalı, p ≥ α dalı ve α = 0,05 sınırı."""
    assert karar(p) == beklenen


def test_tc04b_karar_gecersiz_p():
    """TC04b · Beyaz kutu: hata dalı, p değeri [0, 1] dışındaysa ValueError."""
    with pytest.raises(ValueError):
        karar(1.2)


def test_tc05_rank_biserial_bilinen_degerler():
    """TC05 · Birim: U = n1·n2/2 → etki 0; U = 0 → etki 1; geçersiz grup büyüklüğü reddedilir."""
    assert rank_biserial(50, 10, 10) == pytest.approx(0.0)
    assert rank_biserial(0, 10, 10) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        rank_biserial(5, 0, 10)


def test_tc05b_ayni_gruplar_fark_yok():
    """TC05b · Birim: iki grup aynı dağılımdaysa p = 1 ve etki 0 olmalı."""
    df = pd.DataFrame({"calisiyor": [1, 1, 1, 0, 0, 0], "x": [1, 2, 3, 1, 2, 3]})
    s = iki_grup(df, "x", "deneme")
    assert s["p"] == pytest.approx(1.0)
    assert s["etki"] == "r_rb = 0.000"
    # Tabakalı kontrol: gruplar derste aynıysa fark 0 ve p = 1; tek gruplu ders (B) hesaba katılmaz
    tek = pd.DataFrame({"ders": ["B", "B"], "calisiyor": [1, 1], "x": [9, 9]})
    k = ders_tabakali_kontrol(pd.concat([df.assign(ders="A"), tek]), "x", tekrar=200)
    assert (k["ders_sayisi"], k["van_elteren_p"], k["permutasyon_p"]) == (1, 1.0, 1.0)


def test_tc10_fisher_tablo_boyutu(veri):
    """TC10 · Birim: 'Hiç' devam kategorisi yoksa tablo 2×2 olur; 3 kategori gelirse açık hata verilir."""
    assert devam_fisher(veri)["test"].startswith("Fisher")
    bozuk = veri.copy()
    bozuk.loc[bozuk.index[0], "devam"] = 3
    with pytest.raises(ValueError, match="2×2"):
        devam_fisher(bozuk)


def test_tc07_regresyon_raporlanan_sonuclar(veri):
    """TC07 · Regresyon: makaledeki sayılar kod değişikliklerinden sonra da aynı çıkmalı."""
    # Hipotez testleri: (istatistik, p, karar)
    t = tum_testler(veri).set_index("hipotez")
    beklenen = {
        "H_a: Kümülatif GNO": (2258.5, 0.690, "H₀ reddedilemedi"),
        "H_b: Dönem sonu ders notu": (1891.5, 0.051, "H₀ reddedilemedi"),
        "H_c: Derse devam × çalışma": (0.87, 0.839, "H₀ reddedilemedi"),
        "H_d: Haftalık ders çalışma × GNO": (0.046, 0.580, "H₀ reddedilemedi"),
        "H_d: Her zaman devam × GNO": (0.179, 0.031, "H₀ reddedildi"),
    }
    for ad, (ist, p, sonuc) in beklenen.items():
        assert t.loc[ad, "istatistik"] == pytest.approx(ist, abs=5e-3), ad
        assert t.loc[ad, "p"] == pytest.approx(p, abs=6e-4), ad
        assert t.loc[ad, "karar"] == sonuc, ad
    assert t.loc["H_a: Kümülatif GNO", "etki"] == "r_rb = 0.040"
    assert t.loc["H_b: Dönem sonu ders notu", "etki"] == "r_rb = 0.196"
    assert "Welch t = -2.10, p = 0.0383" in t.loc["H_b: Dönem sonu ders notu", "ek_bilgi"]

    # Ders (karıştırıcı) kontrolü
    d1 = ders_ici_kontrol(veri, 1)
    assert (d1["n"], d1["calisan"], d1["ort_calisan"], d1["ort_calismayan"]) == (66, 20, 1.95, 2.43)
    assert d1["p"] == pytest.approx(0.234, abs=5e-4)
    k = ders_tabakali_kontrol(veri)
    assert (k["ders_sayisi"], k["calisan_ort_dusuk_ders"], k["van_elteren_z"]) == (9, 9, -2.21)
    assert k["van_elteren_p"] == pytest.approx(0.027, abs=5e-4)
    assert k["ders_ici_fark"] == pytest.approx(-0.51, abs=5e-3)
    assert k["permutasyon_p"] == pytest.approx(0.06, abs=6e-3)

    # Betimsel tablo
    o = betimsel_ozet(veri)
    cal, cmy = o.loc["Çalışıyor"], o.loc["Çalışmıyor"]
    assert list(cal[["n", "kum_gno_kod_ort", "not_kod_ort", "not_medyan", "haftalik_calisma_ort", "her_zaman_devam_oran",
                     "gno_3_ustu_oran"]]) == pytest.approx([49, 3.061, 2.714, 2, 2.347, 0.776, 0.429])
    assert list(cmy[["n", "kum_gno_kod_ort", "not_kod_ort", "not_medyan", "haftalik_calisma_ort", "her_zaman_devam_oran",
                     "gno_3_ustu_oran"]]) == pytest.approx([96, 3.156, 3.490, 3, 2.125, 0.750, 0.458])
    y = yuzde_tablo(veri, "not_kodu", ETIKET_NOT)
    assert list(y.loc["FF"]) == [3.1, 10.2] and list(y.loc["AA"]) == [14.6, 6.1]

    # Karar ağacı
    ml = karar_agaci_cv(veri)
    assert ml["agac_dogruluk"] == pytest.approx(0.497, abs=5e-4)
    assert ml["agac_std"] == pytest.approx(0.035, abs=5e-4)
    assert ml["temel_dogruluk"] == pytest.approx(0.552, abs=5e-4)

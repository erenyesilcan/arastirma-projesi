"""İstatistik katmanı testleri (beyaz kutu, birim, regresyon)."""
import pandas as pd
import pytest

from calisma_basari.istatistik import (devam_fisher, ders_ici_kontrol, iki_grup, karar, karar_agaci_cv,
                                       rank_biserial, tum_testler)
from calisma_basari.veri import hazirla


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


def test_tc10_fisher_tablo_boyutu(veri):
    """TC10 · Birim: 'Hiç' devam kategorisi yoksa tablo 2×2 olur; 3 kategori gelirse açık hata verilir."""
    assert devam_fisher(veri)["test"].startswith("Fisher")
    bozuk = veri.copy()
    bozuk.loc[bozuk.index[0], "devam"] = 3
    with pytest.raises(ValueError, match="2×2"):
        devam_fisher(bozuk)


def test_tc07_regresyon_raporlanan_sonuclar(veri):
    """TC07 · Regresyon: raporda yazan sayılar kod değişikliklerinden sonra da aynı çıkmalı."""
    t = tum_testler(veri).set_index("hipotez")
    assert t.loc["H_a: Kümülatif GNO", "p"] == pytest.approx(0.690, abs=5e-4)
    assert t.loc["H_b: Dönem sonu ders notu", "p"] == pytest.approx(0.051, abs=5e-4)
    assert t.loc["H_c: Derse devam × çalışma", "p"] == pytest.approx(0.839, abs=5e-4)
    assert t.loc["H_d: Her zaman devam × GNO", "istatistik"] == pytest.approx(0.179, abs=5e-4)
    assert t.loc["H_d: Her zaman devam × GNO", "karar"] == "H₀ reddedildi"
    d1 = ders_ici_kontrol(veri, 1)
    assert (d1["n"], d1["calisan"]) == (66, 20) and d1["p"] == pytest.approx(0.234, abs=5e-4)
    ml = karar_agaci_cv(veri)
    assert ml["agac_dogruluk"] == pytest.approx(0.497, abs=5e-4)
    assert ml["temel_dogruluk"] == pytest.approx(0.552, abs=5e-4)

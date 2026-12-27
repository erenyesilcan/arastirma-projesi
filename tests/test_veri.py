"""Veri katmanı testleri (birim, kara kutu, hata tahmini)."""
import pandas as pd
import pytest

from calisma_basari.veri import GECERLI_ARALIK, dogrula, hazirla, veri_yukle, yeniden_kodla


def _ornek(**degisiklik):
    """Geçerli kodlardan oluşan küçük bir yapay tablo (yalnızca test girdisi)."""
    satir = {"ogrenci_no": "S1", "yas_grubu": 1, "cinsiyet": 1, "ek_is": 1, "haftalik_calisma": 2,
             "devam": 1, "kum_gno": 3, "beklenen_gno": 3, "ders": 1, "not_kodu": 4}
    satir.update(degisiklik)
    return pd.DataFrame([satir])


@pytest.mark.parametrize("ek_is, beklenen", [(1, 1), (2, 0)])
def test_tc01_calisma_durumu_esdeger_bolmeler(ek_is, beklenen):
    """TC01 · Kara kutu, eşdeğer bölümleme: 'Evet'(1) → çalışıyor=1, 'Hayır'(2) → çalışıyor=0."""
    sonuc = yeniden_kodla(_ornek(ek_is=ek_is))
    assert sonuc.loc[0, "calisiyor"] == beklenen
    assert sonuc.loc[0, "calisma_durumu"] == ("Çalışıyor" if beklenen else "Çalışmıyor")


@pytest.mark.parametrize("kod, beklenen", [(3, 0), (4, 1), (5, 1)])
def test_tc02_gno_3_sinir_degeri(kod, beklenen):
    """TC02 · Sınır değer analizi: 2.50–2.99 (kod 3) → 0; 3.00–3.49 (kod 4) sınırın hemen üstü → 1."""
    assert yeniden_kodla(_ornek(kum_gno=kod)).loc[0, "gno_3_ustu"] == beklenen


@pytest.mark.parametrize("sutun, gecersiz", [("not_kodu", 8), ("not_kodu", -1), ("kum_gno", 0),
                                             ("ek_is", 3), ("devam", 4)])
def test_tc03_aralik_disi_kodlar_reddedilir(sutun, gecersiz):
    """TC03 · Geçersiz bölmeler: aralık dışındaki her kod ValueError ile reddedilmeli."""
    with pytest.raises(ValueError, match=sutun):
        dogrula(_ornek(**{sutun: gecersiz}))


@pytest.mark.parametrize("sutun", list(GECERLI_ARALIK))
def test_tc03b_gecerli_sinirlar_kabul_edilir(sutun):
    """TC03b · Geçerli bölmenin iki ucu (alt ve üst sınır) kabul edilmeli."""
    alt, ust = GECERLI_ARALIK[sutun]
    for deger in (alt, ust):
        assert dogrula(_ornek(**{sutun: deger})) is not None


def test_tc09_hata_tahmini_bos_eksik_ve_olmayan_dosya(tmp_path):
    """TC09 · Deneyim tabanlı (hata tahmini): boş tablo, eksik değer, eksik sütun ve olmayan dosya."""
    with pytest.raises(ValueError, match="boş"):
        dogrula(_ornek().iloc[0:0])
    with pytest.raises(ValueError, match="eksik değer"):
        dogrula(_ornek(devam=None))
    with pytest.raises(ValueError, match="Eksik sütun"):
        dogrula(_ornek().drop(columns=["devam"]))
    with pytest.raises(FileNotFoundError):
        veri_yukle(tmp_path / "olmayan.csv")
    bozuk = tmp_path / "bozuk.csv"
    bozuk.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="beklenen sütunlar"):
        veri_yukle(bozuk)


def test_tc06_entegrasyon_gercek_veri():
    """TC06 · Entegrasyon: okuma → doğrulama → yeniden kodlama gerçek UCI verisinde birlikte çalışmalı."""
    veri = hazirla()
    assert veri.shape[0] == 145
    assert int(veri["calisiyor"].sum()) == 49
    assert veri["ogrenci_no"].is_unique
    assert set(veri["devam"].unique()) == {1, 2}

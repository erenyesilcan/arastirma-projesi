"""Sistem testi: komut satırı uygulaması uçtan uca."""
import json
import subprocess
import sys
from pathlib import Path

from calisma_basari.__main__ import BEKLENEN_DOSYALAR, main

KOK = Path(__file__).resolve().parents[1]


def test_tc08_cli_uctan_uca(tmp_path):
    """TC08 · Sistem: `python -m calisma_basari` çıkış kodu 0 ile biter ve 10 çıktının hepsini üretir."""
    cikti = tmp_path / "sonuc"
    calisma = subprocess.run([sys.executable, "-m", "calisma_basari", "--cikti", str(cikti)],
                             capture_output=True, text=True, cwd=KOK, env={"PYTHONPATH": str(KOK / "src"),
                                                                           "PATH": "/usr/bin:/bin"})
    assert calisma.returncode == 0, calisma.stderr
    assert "Öğrenci sayısı: 145" in calisma.stdout
    for dosya in BEKLENEN_DOSYALAR:
        assert (cikti / dosya).is_file() and (cikti / dosya).stat().st_size > 0, dosya
    rapor = json.loads((cikti / "sonuc.json").read_text(encoding="utf-8"))
    assert rapor["n"] == 145 and len(rapor["testler"]) == 6


def test_tc08b_cli_hatali_girdi(tmp_path, capsys):
    """TC08b · Sistem (olumsuz senaryo): olmayan veri dosyasında çıkış kodu 1 ve anlaşılır hata mesajı."""
    kod = main(["--veri", str(tmp_path / "yok.csv"), "--cikti", str(tmp_path / "o")])
    assert kod == 1
    assert "Veri dosyası bulunamadı" in capsys.readouterr().err


def test_tc08c_cli_ayni_surecte(tmp_path, capsys):
    """TC08c · Sistem: aynı işlem içinde main() çağrısı; özet çıktısı ve karar satırları yazdırılmalı."""
    assert main(["--cikti", str(tmp_path / "o")]) == 0
    cikti = capsys.readouterr().out
    assert "H₀ reddedildi" in cikti and "Karar ağacı" in cikti
    assert all((tmp_path / "o" / d).is_file() for d in BEKLENEN_DOSYALAR)

"""Şekil 1–4 grafiklerinin üretilmesi."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .veri import ETIKET_CALISMA  # noqa: E402

RENK = {"Çalışmıyor": "#2a78d6", "Çalışıyor": "#eb6834"}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.18, "font.size": 10})


def _grup_cubuk(ax, tablo: pd.DataFrame) -> None:
    x = np.arange(len(tablo.index)); w = 0.38
    for i, grup in enumerate(["Çalışmıyor", "Çalışıyor"]):
        ax.bar(x + (i - 0.5) * w, tablo[grup], width=w - 0.03, color=RENK[grup], label=grup, zorder=3)
    ax.set_xticks(x, tablo.index); ax.set_ylabel("Grup içindeki öğrenci (%)")
    ax.legend(frameon=False); ax.grid(axis="x", visible=False)


def grup_cubuk(tablo: pd.DataFrame, baslik: str, xetiket: str, dosya: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4))
    _grup_cubuk(ax, tablo); ax.set_xlabel(xetiket)
    if baslik:
        ax.set_title(baslik, loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(dosya, dpi=200); plt.close(fig)
    return dosya


def devam_ve_calisma(veri: pd.DataFrame, devam_tablo: pd.DataFrame, dosya: Path, basliklar: bool = True) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    _grup_cubuk(axes[0], devam_tablo)
    if basliklar:
        axes[0].set_title("Şekil 3. Derse devam", loc="left", fontsize=11)
    else:
        axes[0].set_title("(a) Derse devam", loc="left", fontsize=11)
    oran = veri.groupby("haftalik_calisma")["gno_3_ustu"].agg(["mean", "size"])
    axes[1].bar([ETIKET_CALISMA[k] for k in oran.index], oran["mean"] * 100, color="#2a78d6", zorder=3, width=0.6)
    for i, (m, s) in enumerate(zip(oran["mean"], oran["size"])):
        axes[1].text(i, m * 100 + 1.5, f"n={s}", ha="center", fontsize=8, color="#52514e")
    axes[1].set_ylabel("GNO ≥ 3.00 olanların oranı (%)"); axes[1].set_xlabel("Haftalık ders çalışma süresi")
    axes[1].set_title("Şekil 4. Ders çalışma süresi ve yüksek GNO" if basliklar else "(b) Ders çalışma süresi ve GNO ≥ 3.00",
                      loc="left", fontsize=11)
    axes[1].grid(axis="x", visible=False)
    fig.tight_layout(); fig.savefig(dosya, dpi=200); plt.close(fig)
    return dosya

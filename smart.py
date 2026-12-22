from __future__ import annotations
import pandas as pd

import config

CRITERIA = ["harga", "rating", "bahan_aktif"]
CRITERIA_LABEL = {"harga": "Harga (cost)", "rating": "Rating (benefit)", "bahan_aktif": "Bahan aktif sesuai (benefit)"}


def normalize_weights(w_harga: int, w_rating: int, w_bahan: int):
    """Bobot mentah 1-5 dari formulir pengguna -> bobot ternormalisasi (jumlah = 1). Mengembalikan (w, raw)."""
    raw = {"harga": float(w_harga), "rating": float(w_rating), "bahan_aktif": float(w_bahan)}
    tot = sum(raw.values())
    return {c: raw[c] / tot for c in CRITERIA}, raw


TIPE = {"harga": "cost", "rating": "benefit", "bahan_aktif": "benefit"}
KOLOM = {"harga": "harga_num", "rating": "rating_num", "bahan_aktif": "jumlah_bahan_cocok"}
KOLOM_U = {"harga": "u_harga", "rating": "u_rating", "bahan_aktif": "u_bahan"}


def decision_matrix(cands: pd.DataFrame) -> pd.DataFrame:
    """Matriks keputusan X: baris = kandidat, kolom = kriteria (nilai asli)."""
    return pd.DataFrame({c: cands[KOLOM[c]].astype(float) for c in CRITERIA}, index=cands.index)


def normalize_matrix(X: pd.DataFrame) -> pd.DataFrame:
    """Matriks ternormalisasi R (nilai utilitas 0-1).
    cost    : r = (max - x) / (max - min)   -> makin murah makin besar
    benefit : r = (x - min) / (max - min)   -> makin tinggi makin besar
    """
    R = pd.DataFrame(index=X.index, columns=X.columns, dtype=float)
    for c in X.columns:
        lo, hi = X[c].min(), X[c].max()
        if hi == lo:                                  # satu kandidat / nilai sama -> tanpa pembagian nol
            R[c] = 1.0
        elif TIPE[c] == "cost":
            R[c] = (hi - X[c]) / (hi - lo)
        else:
            R[c] = (X[c] - lo) / (hi - lo)
    if "rating" in R:
        R["rating"] = R["rating"].where(X["rating"].notna(), config.RATING_NETRAL)
    return R


def weighted_matrix(R: pd.DataFrame, w: dict) -> pd.DataFrame:
    """Matriks terbobot V = R x bobot. Jumlah tiap baris = skor akhir Ui."""
    return R * pd.Series(w)[R.columns]


def run_smart(cands: pd.DataFrame, w: dict) -> pd.DataFrame:
    p = cands.copy()
    if p.empty:
        return p.assign(u_harga=[], u_rating=[], u_bahan=[], smart=[], peringkat=[])
    R = normalize_matrix(decision_matrix(p))
    for c in CRITERIA:
        p[KOLOM_U[c]] = R[c]
    p["smart"] = weighted_matrix(R, w).sum(axis=1)
    p = p.sort_values(["smart", "sim"], ascending=False).reset_index(drop=True)
    p["peringkat"] = p.index + 1
    return p

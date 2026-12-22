"""Foto produk di assets/gambar_produk. Nama file = nama produk (jpg/jpeg/png/webp).

Cek foto yang belum ada:  python foto.py
"""
import re
from pathlib import Path

FOTO_DIR = Path(__file__).parent / "assets" / "gambar_produk"
EKSTENSI = {".jpg", ".jpeg", ".png", ".webp"}


def _kunci(teks: str) -> str:
    """Abaikan huruf besar/kecil, spasi, dan tanda baca."""
    return re.sub(r"[^a-z0-9]", "", str(teks).lower().replace("α", "a"))


def cari_foto(brand: str, nama: str) -> Path | None:
    """Menerima 'Nama Produk.jpg' atau 'Brand Nama Produk.jpg', boleh di dalam subfolder."""
    cocok = {_kunci(nama), _kunci(f"{brand} {nama}")}
    for p in sorted(FOTO_DIR.rglob("*")):
        if p.suffix.lower() in EKSTENSI and _kunci(p.stem) in cocok:
            return p
    return None


if __name__ == "__main__":
    import pandas as pd
    import config as C

    df = pd.read_csv(C.BERSIH_PATH)
    kurang = [f"{r.brand} | {r.nama_produk}" for r in df.itertuples() if not cari_foto(r.brand, r.nama_produk)]
    print(f"Foto ditemukan: {len(df) - len(kurang)}/{len(df)}")
    print("\n".join(kurang))

"""Sentetik test noktaları; gerçek Google koordinatı değildir."""
from __future__ import annotations
import pandas as pd


def ornek_konumlar(df: pd.DataFrame) -> list[tuple[float, float]]:
    """Ankara çevresinde sentetik konumlar döndürür (harita sonuçları değildir)."""
    # Ankara merkezine yakın, yalnızca algoritma demosu için kurgulanmıştır.
    return [(39.90 + i * 0.017 + (i % 3) * .004,
             32.80 + ((i * 7) % 16) * .016) for i in range(len(df))]


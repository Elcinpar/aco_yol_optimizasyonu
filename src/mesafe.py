"""Örnek mod için sentetik ve açıkça gerçek olmayan yönlü mesafeler."""
from __future__ import annotations
import math
from typing import Sequence


def ornek_mesafe_matrisi(koordinatlar: Sequence[tuple[float, float]]) -> list[list[float]]:
    """Sentetik düzlem noktalarından asimetrik, örnek km matrisi üretir."""
    n = len(koordinatlar)
    matrix = [[0.0] * n for _ in range(n)]
    for i, (lat1, lon1) in enumerate(koordinatlar):
        for j, (lat2, lon2) in enumerate(koordinatlar):
            if i != j:
                straight = math.hypot((lat2-lat1)*111, (lon2-lon1)*75)
                # Yol sapması ve tek yön etkisi sadece örnek senaryo içindir.
                factor = 1.18 + ((i * 17 + j * 11) % 13) / 100
                matrix[i][j] = max(1.0, straight * factor + ((i-j) % 4) * 0.7)
    return matrix


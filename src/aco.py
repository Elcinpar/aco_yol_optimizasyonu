"""Yönlü mesafe matrisi üzerinde sıfırdan Karınca Kolonisi Optimizasyonu."""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import List, Sequence, Tuple


@dataclass
class ACOResult:
    """Optimizasyon sonucu; rotada başlangıç düğümü başta ve sonda bulunur."""
    route: List[int]
    distance: float
    history: List[float]


def ant_colony_optimize(
    distance_matrix: Sequence[Sequence[float]], ants: int = 30,
    iterations: int = 150, alpha: float = 1.0, beta: float = 3.0,
    evaporation: float = 0.5, seed: int | None = 42, start: int = 0,
    q: float = 1.0,
) -> ACOResult:
    """Asimetrik TSP turunu ACO ile yaklaşık çözer.

    Mesafeler d[i][j] biçiminde yönlü okunur. Kendi üzerine geçiş ve
    negatif/sonlu olmayan mesafeler kabul edilmez; köşegen sıfır olabilir.
    """
    n = len(distance_matrix)
    if n < 2 or any(len(row) != n for row in distance_matrix):
        raise ValueError("Mesafe matrisi en az 2x2 kare olmalıdır.")
    if not 0 <= start < n:
        raise ValueError("Başlangıç indeksi matris dışında.")
    if ants < 1 or iterations < 1 or alpha < 0 or beta < 0 or q <= 0:
        raise ValueError("Karınca/iterasyon pozitif; alfa/beta negatif olmayan değer olmalı.")
    if not 0 < evaporation < 1:
        raise ValueError("Buharlaşma oranı 0 ile 1 arasında olmalı.")
    d = [[float(x) for x in row] for row in distance_matrix]
    for i in range(n):
        for j in range(n):
            if i != j and (not math.isfinite(d[i][j]) or d[i][j] <= 0):
                raise ValueError("Köşegen dışındaki tüm mesafeler pozitif ve sonlu olmalı.")
    tau = [[1.0 for _ in range(n)] for _ in range(n)]
    rng = random.Random(seed)
    best_route: List[int] | None = None
    best_length = math.inf
    history: List[float] = []
    for _ in range(iterations):
        iteration_best: Tuple[List[int], float] | None = None
        for _ant in range(ants):
            route = [start]
            unvisited = set(range(n))
            unvisited.remove(start)
            while unvisited:
                current = route[-1]
                candidates = sorted(unvisited)
                weights = []
                for nxt in candidates:
                    heuristic = 1.0 / d[current][nxt]
                    weights.append((tau[current][nxt] ** alpha) * (heuristic ** beta))
                total = sum(weights)
                if total <= 0 or not math.isfinite(total):
                    nxt = rng.choice(candidates)
                else:
                    pick = rng.random() * total
                    nxt = candidates[-1]
                    for candidate, weight in zip(candidates, weights):
                        pick -= weight
                        if pick <= 0:
                            nxt = candidate
                            break
                route.append(nxt)
                unvisited.remove(nxt)
            route.append(start)
            length = sum(d[a][b] for a, b in zip(route, route[1:]))
            if iteration_best is None or length < iteration_best[1]:
                iteration_best = (route, length)
            if length < best_length:
                best_route, best_length = route[:], length
        # Buharlaşma yönlü kenarlara ayrı ayrı uygulanır.
        for i in range(n):
            for j in range(n):
                tau[i][j] *= 1.0 - evaporation
        assert iteration_best is not None
        route, length = iteration_best
        for a, b in zip(route, route[1:]):
            tau[a][b] += q / length
        history.append(best_length)
    assert best_route is not None
    return ACOResult(best_route, best_length, history)


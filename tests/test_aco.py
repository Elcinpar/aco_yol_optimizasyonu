import pandas as pd

from src.aco import ant_colony_optimize
from src.konumlar import ornek_konumlar
from src.mesafe import ornek_mesafe_matrisi


def test_ornek_16_nokta_turu_gecerli_ve_tekrarlanabilir():
    df = pd.read_csv("data/okullar.csv")
    coords = ornek_konumlar(df)
    matrix = ornek_mesafe_matrisi(coords)
    result = ant_colony_optimize(matrix, ants=8, iterations=12, seed=17)
    again = ant_colony_optimize(matrix, ants=8, iterations=12, seed=17)
    assert result.route == again.route
    assert result.distance == again.distance
    assert result.route[0] == result.route[-1] == 0
    assert len(result.route) == 17
    assert set(result.route[1:-1]) == set(range(1, 16))
    assert result.distance > 0
    assert len(result.history) == 12
    assert all(a >= b for a, b in zip(result.history, result.history[1:]))


def test_yonlu_mesafe_kullanilir():
    matrix = [[0, 1, 50], [50, 0, 1], [1, 50, 0]]
    result = ant_colony_optimize(matrix, ants=5, iterations=10, seed=2, alpha=0, beta=5)
    assert result.distance == sum(matrix[a][b] for a, b in zip(result.route, result.route[1:]))


def test_gecersiz_girdi_reddedilir():
    try:
        ant_colony_optimize([[0, 0], [2, 0]])
        assert False, "Sıfır mesafe kabul edilmemeli."
    except ValueError:
        pass


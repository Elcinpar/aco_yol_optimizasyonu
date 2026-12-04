"""Google Maps Geocoding, Distance Matrix ve Directions HTTP istemcisi."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import requests

BASE = "https://maps.googleapis.com/maps/api"


class GoogleMapsError(RuntimeError):
    """Google Maps isteği/yanıtı başarısız olduğunda."""


def geocode(address: str, api_key: str) -> tuple[float, float]:
    r = requests.get(f"{BASE}/geocode/json", params={"address": address, "key": api_key}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("status") != "OK" or not data.get("results"):
        raise GoogleMapsError(f"Geocoding başarısız: {data.get('status')} {data.get('error_message','')}")
    loc = data["results"][0]["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"])


def geocode_cached(address: str, api_key: str, cache_file: str | Path = "data/cache/geocodes.json") -> tuple[float, float]:
    """Geocode sonucunu anahtardan bağımsız adres hash'iyle yerel JSON önbellekte tutar."""
    path = Path(cache_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    cache_key = hashlib.sha256(address.strip().lower().encode("utf-8")).hexdigest()
    try:
        cache = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}
    if cache_key in cache:
        return tuple(cache[cache_key])
    coordinate = geocode(address, api_key)
    cache[cache_key] = list(coordinate)
    path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    return coordinate


def distance_matrix(coordinates: list[tuple[float, float]], api_key: str) -> list[list[float]]:
    """Sürüş mesafelerini km cinsinden yönlü döndürür; 100 öğe sınırını bloklar."""
    if len(coordinates) > 16:
        raise ValueError("Google Distance Matrix isteği bu uygulamada en çok 16 konum destekler.")
    n = len(coordinates)
    out = [[0.0] * n for _ in range(n)]
    # Legacy Distance Matrix öğe sınırını aşmamak için 10x10 bloklar.
    for oi in range(0, n, 10):
        for di in range(0, n, 10):
            origins = coordinates[oi:oi + 10]
            destinations = coordinates[di:di + 10]
            origin_text = "|".join(f"{lat},{lon}" for lat, lon in origins)
            destination_text = "|".join(f"{lat},{lon}" for lat, lon in destinations)
            r = requests.get(f"{BASE}/distancematrix/json",
                             params={"origins": origin_text, "destinations": destination_text,
                                     "mode": "driving", "units": "metric", "key": api_key}, timeout=60)
            r.raise_for_status()
            data = r.json()
            if data.get("status") != "OK":
                raise GoogleMapsError(f"Distance Matrix başarısız: {data.get('status')} {data.get('error_message','')}")
            for i, row in enumerate(data["rows"]):
                for j, cell in enumerate(row["elements"]):
                    if cell.get("status") != "OK":
                        raise GoogleMapsError(f"Bir konum çifti için yol bulunamadı: {cell.get('status')}")
                    out[oi + i][di + j] = cell["distance"]["value"] / 1000.0
    return out


def directions(coordinates: list[tuple[float, float]], route: list[int], api_key: str) -> dict:
    """Sıralı rotanın Directions yanıtını ve kodlanmış gerçek yol geometrisini alır."""
    ordered = [coordinates[i] for i in route]
    origin, destination = ordered[0], ordered[-1]
    waypoints = "|".join(f"{lat},{lon}" for lat, lon in ordered[1:-1])
    params = {"origin": f"{origin[0]},{origin[1]}", "destination": f"{destination[0]},{destination[1]}",
              "mode": "driving", "key": api_key}
    if waypoints:
        params["waypoints"] = "optimize:false|" + waypoints
    r = requests.get(f"{BASE}/directions/json", params=params, timeout=60)
    r.raise_for_status()
    data = r.json()
    if data.get("status") != "OK" or not data.get("routes"):
        raise GoogleMapsError(f"Directions başarısız: {data.get('status')} {data.get('error_message','')}")
    return data["routes"][0]


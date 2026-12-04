"""Streamlit arayüzü: Ankara ACO rota optimizasyonu."""
from pathlib import Path
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src.aco import ant_colony_optimize
from src.google_maps import GoogleMapsError, geocode_cached, distance_matrix, directions
from src.konumlar import ornek_konumlar
from src.mesafe import ornek_mesafe_matrisi

ROOT = Path(__file__).parent
st.set_page_config(page_title="Ankara ACO Rota Planlayıcı", page_icon="🐜", layout="wide")


def api_key():
    try:
        return st.secrets.get("GOOGLE_MAPS_API_KEY", "")
    except Exception:
        return ""


@st.cache_data(show_spinner=False)
def cached_geocodes(addresses: tuple[str, ...], key: str):
    return [geocode_cached(address, key, ROOT / "data" / "cache" / "geocodes.json") for address in addresses]


def decode_polyline(encoded: str):
    """Google encoded polyline kodlamasını (lat, lon) noktalarına çevirir."""
    points, index, lat, lon = [], 0, 0, 0
    while index < len(encoded):
        values = []
        for _ in range(2):
            shift = result = 0
            while True:
                b = ord(encoded[index]) - 63
                index += 1
                result |= (b & 0x1f) << shift
                shift += 5
                if b < 0x20:
                    break
            values.append(~(result >> 1) if result & 1 else (result >> 1))
        lat += values[0]
        lon += values[1]
        points.append((lat / 1e5, lon / 1e5))
    return points


st.title("🐜 Ankara okul dağıtımı · ACO rota planlayıcı")
st.caption("Ankara İl Millî Eğitim Müdürlüğü’nden başlayıp 15 okulu bir kez ziyaret eden tur.")
df = pd.read_csv(ROOT / "data" / "okullar.csv")
with st.sidebar:
    st.header("Çalışma modu")
    mode = st.radio("Veri kaynağı", ["Örnek veri (sentetik)", "Google Maps API"])
    st.caption("Örnek moddaki noktalar ve yol uzunlukları sentetiktir; gerçek adres sonuçları değildir.")
    st.divider()
    st.header("ACO parametreleri")
    ants = st.number_input("Karınca sayısı", min_value=1, max_value=300, value=35)
    iterations = st.number_input("İterasyon sayısı", min_value=1, max_value=1000, value=150)
    alpha = st.slider("α · feromon etkisi", 0.0, 5.0, 1.0, 0.1)
    beta = st.slider("β · yakınlık etkisi", 0.0, 8.0, 3.0, 0.1)
    evaporation = st.slider("Buharlaşma oranı", 0.05, 0.95, 0.5, 0.05)
    seed = st.number_input("Rastgelelik tohumu", min_value=0, max_value=999999, value=42)

st.subheader("Dağıtım noktaları")
st.dataframe(df[["tur", "ad", "ilce", "adres"]], hide_index=True, use_container_width=True)
st.info("Tur başlangıcı ve bitişi Ankara İl Millî Eğitim Müdürlüğü’dür. Mesafeler yönlü olarak hesaplanır.")

if mode == "Google Maps API":
    key = api_key()
    if not key or key == "BURAYA_KENDI_API_ANAHTARINIZI_GIRIN":
        st.warning("Google Maps API anahtarı bulunamadı. .streamlit/secrets.toml dosyasına kendi anahtarınızı ekleyin. Gerçek veri alınmadı.")
        st.stop()
    st.success("Google Maps API modu etkin. Koordinatlar, sürüş matrisi ve rota geometrisi Google Maps'ten alınır.")
    if st.button("Google verisiyle rotayı hesapla", type="primary"):
        try:
            addresses = tuple(df.adres.tolist())
            with st.spinner("Adresler doğrulanıyor ve Google Maps verisi alınıyor…"):
                coords = cached_geocodes(addresses, key)
                matrix = distance_matrix(coords, key)
                result = ant_colony_optimize(matrix, int(ants), int(iterations), alpha, beta, evaporation, int(seed))
                route_data = directions(coords, result.route, key)
            st.session_state["result"] = (result, coords, "google", route_data)
        except Exception as exc:
            st.error(f"Google Maps isteği tamamlanamadı: {exc}")
else:
    st.warning("ÖRNEK VERİ MODU — koordinatlar ve mesafeler sentetiktir; Google Maps sonuçları değildir.")
    if st.button("Örnek veride ACO’yu çalıştır", type="primary"):
        coords = ornek_konumlar(df)
        matrix = ornek_mesafe_matrisi(coords)
        result = ant_colony_optimize(matrix, int(ants), int(iterations), alpha, beta, evaporation, int(seed))
        st.session_state["result"] = (result, coords, "sample", None)

if "result" in st.session_state:
    result, coords, result_mode, route_data = st.session_state["result"]
    names = df.ad.tolist()
    order = result.route
    a, b = st.columns(2)
    a.metric("En iyi tur uzunluğu", f"{result.distance:.1f} km")
    b.metric("Ziyaret edilen okul", f"{len(order) - 2} / 15")
    st.subheader("Ziyaret sırası")
    for idx, node in enumerate(order):
        label = "BAŞLANGIÇ" if idx == 0 else ("DÖNÜŞ" if idx == len(order) - 1 else f"{idx:02d}")
        st.write(f"**{label}** · {names[node]} — {df.iloc[node].ilce}")
    st.subheader("İterasyonlara göre en iyi mesafe")
    st.line_chart(pd.DataFrame({"En iyi mesafe (km)": result.history}), height=280)
    st.subheader("Rota haritası")
    center = [sum(x[0] for x in coords) / len(coords), sum(x[1] for x in coords) / len(coords)]
    fmap = folium.Map(location=center, zoom_start=8, tiles="CartoDB positron")
    for rank, node in enumerate(order[:-1]):
        folium.Marker(coords[node], tooltip=f"{rank}. {names[node]}",
                      popup=f"{names[node]} ({df.iloc[node].ilce})",
                      icon=folium.Icon(color="green" if rank == 0 else "blue",
                                       icon="home" if rank == 0 else "school", prefix="fa")).add_to(fmap)
    if result_mode == "google":
        route_points = []
        for leg in route_data["legs"]:
            for step in leg["steps"]:
                route_points.extend(decode_polyline(step["polyline"]["points"]))
        folium.PolyLine(route_points, color="#2563eb", weight=5, opacity=.85).add_to(fmap)
        st.caption("Çizgi Google Directions API’den alınan gerçek yol geometrisidir.")
    else:
        folium.PolyLine([coords[i] for i in order], color="#e11d48", weight=4, opacity=.8,
                        dash_array="8").add_to(fmap)
        st.caption("Çizgi sentetik test noktaları arasındaki düz çizgidir; gerçek yol geometrisi değildir.")
    st_folium(fmap, use_container_width=True, height=550)

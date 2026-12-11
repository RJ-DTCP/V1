import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
from tempfile import NamedTemporaryFile

st.set_page_config(
    page_title="KML / GeoJSON Viewer",
    layout="wide"
)

st.title("🗺️ KML / GeoJSON Viewer")

uploaded_file = st.file_uploader(
    "Upload KML or GeoJSON",
    type=["kml", "geojson", "json"]
)

if uploaded_file:

    suffix = uploaded_file.name.split(".")[-1]

    with NamedTemporaryFile(delete=False, suffix=f".{suffix}") as tmp:
        tmp.write(uploaded_file.read())
        filepath = tmp.name

    try:

        if suffix.lower() == "kml":
            gpd.io.file.fiona.drvsupport.supported_drivers["KML"] = "rw"
            gdf = gpd.read_file(filepath, driver="KML")

        else:
            gdf = gpd.read_file(filepath)

        st.success(f"Loaded {len(gdf)} features")

        bounds = gdf.total_bounds

        center_lat = (bounds[1] + bounds[3]) / 2
        center_lon = (bounds[0] + bounds[2]) / 2

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=15,
            tiles="OpenStreetMap"
        )

        folium.GeoJson(
            gdf.to_json(),
            name="Layer"
        ).add_to(m)

        folium.LayerControl().add_to(m)

        m.fit_bounds([
            [bounds[1], bounds[0]],
            [bounds[3], bounds[2]]
        ])

        st_folium(
            m,
            use_container_width=True,
            height=700
        )

        with st.expander("Attribute Table"):
            st.dataframe(gdf)

    except Exception as e:
        st.error(str(e))

else:
  st.info("Upload a KML or GeoJSON file to begin.")
    st.info("Upload a KML or GeoJSON file to begin.")

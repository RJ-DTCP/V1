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

    extension = uploaded_file.name.split(".")[-1].lower()

    with NamedTemporaryFile(
        delete=False,
        suffix=f".{extension}"
    ) as tmp_file:

        tmp_file.write(uploaded_file.read())
        file_path = tmp_file.name

    try:

        # Read file
        if extension == "kml":

            gpd.io.file.fiona.drvsupport.supported_drivers[
                "KML"
            ] = "rw"

            gdf = gpd.read_file(
                file_path,
                driver="KML"
            )

        else:

            gdf = gpd.read_file(file_path)

        # Convert to WGS84 if needed
        if gdf.crs is not None:
            gdf = gdf.to_crs(epsg=4326)

        st.success(
            f"Loaded {len(gdf)} feature(s)"
        )

        # Get extent
        bounds = gdf.total_bounds

        minx, miny, maxx, maxy = bounds

        center_lat = (miny + maxy) / 2
        center_lon = (minx + maxx) / 2

        # Create OSM map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=14,
            tiles="OpenStreetMap"
        )

        # Add uploaded layer
        folium.GeoJson(
            data=gdf.to_json(),
            name="Uploaded Layer",
            tooltip=folium.GeoJsonTooltip(
                fields=list(gdf.columns[:-1])
                if len(gdf.columns) > 1
                else None
            )
        ).add_to(m)

        # Zoom to layer extent
        m.fit_bounds([
            [miny, minx],
            [maxy, maxx]
        ])

        folium.LayerControl().add_to(m)

        # Show map
        st_folium(
            m,
            use_container_width=True,
            height=700
        )

        # Show attributes
        with st.expander("Attribute Table"):

            st.dataframe(
                gdf.drop(
                    columns="geometry",
                    errors="ignore"
                )
            )

    except Exception as e:

        st.error(
            f"Error reading file: {e}"
        )

else:

    st.info(
        "Upload a KML or GeoJSON file to display it on OpenStreetMap."
    )

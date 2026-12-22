#!/usr/bin/env python3
"""Generates plugin.json and src/catalog.rs from the tables below.

    python3 scripts/generate.py

Edit the services (SERVICES), the layers (the group lists), the tab (TAB) and the texts here,
never the generated files (plugin.json, src/catalog.rs, scripts/layers.json and the layer table
in README.md). scripts/check_layers.py adds and draws every layer through the built plugin.

The manifest's text is English, with a Spanish table in `i18n`: RustGIS shows a plugin's text in
the interface language, and has no Catalan, Galician or Basque interface to show others in. The
layers' labels are the official Spanish names in every language.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADER = {
    "id": "capas-espana",
    "name": "Capas de España",
    "version": "0.2.1",
    "description": (
        "Spain's main public WMS and WMTS layers on a tab of their own: current and historical PNOA "
        "orthophotos, the National Topographic Map, relief, land cover (SIOSE, CORINE), the Forest Map, "
        "Natura 2000, flood zones, transport, the Camino de Santiago, the cadastre, SIGPAC, postal "
        "codes, geology, earthquakes and more, from the IGN, MITECO, the Cadastre, FEGA and IGME. With a skill for AI agents."
    ),
    "author": "robermaps",
    "homepage": "https://github.com/robermaps/rustgis-capas-espana",
    "license": "MIT",
    "entry": "plugin.wasm",
    "abi": 1,
    # The version it was tested on: the desktop's `service.add` reading off the frame is needed.
    "minRustgisVersion": "0.11.0",
    "permissions": ["edit", "network"],
    # What an AI agent needs to know to use the layers: skills/<name>/SKILL.md.
    "skills": ["mapas-de-espana"],
}

DESCRIPTION_ES = (
    "Las principales capas WMS y WMTS públicas de España en una pestaña propia: ortofotos PNOA actuales "
    "e históricas, el Mapa Topográfico Nacional, relieve, ocupación del suelo (SIOSE, CORINE), el Mapa "
    "Forestal, Red Natura 2000, zonas inundables, transportes, el Camino de Santiago, el Catastro, el SIGPAC, "
    "códigos postales, geología, terremotos y más, del IGN, el MITECO, el Catastro, el FEGA y el IGME. Con una skill para agentes de IA."
)

# Credits: who the data is from, said when a layer is added (service.add can't give the layer a
# credit line of its own).
IGN = "© Instituto Geográfico Nacional de España (CC BY 4.0)"
SCNE = "© Sistema Cartográfico Nacional (CC BY 4.0 scne.es)"
CAMINO = "© Instituto Geográfico Nacional de España (CC BY 4.0); etapas: Federación Española de Asociaciones de Amigos del Camino de Santiago (FEAACS)"
PNOA = "PNOA cedido por © Instituto Geográfico Nacional de España (CC BY 4.0)"
LAND = "© Instituto Geográfico Nacional de España (CC BY 4.0); CORINE Land Cover © Unión Europea, Copernicus"
MITECO = "© Ministerio para la Transición Ecológica y el Reto Demográfico"
CATASTRO = "© Dirección General del Catastro"
FEGA = "© Fondo Español de Garantía Agraria (FEGA)"
PORTS = "© Puertos del Estado (CC BY 4.0)"
# Worded as the IGME's reuse terms ask.
IGME = "© CN Instituto Geológico y Minero de España (IGME)"
SENTINEL = "© Sistema Cartográfico Nacional (CC BY 4.0 scne.es); contiene datos Copernicus Sentinel modificados"

IGME_WMS = "https://mapas.igme.es/gis/services/Cartografia_Geologica/{}/MapServer/WMSServer"
IGME_THEMES_WMS = "https://mapas.igme.es/gis/services/{}/MapServer/WMSServer"
IEPNB_WMS = "https://iepnb.gob.es/geoserver/{}/wms"
ZI_WMS = "https://gis.miteco.gob.es/geoserver/agua/{}/wms"

# key: (type, capabilities address, credit).
SERVICES = {
    "pnoa-ma": ("wmts", "https://www.ign.es/wmts/pnoa-ma", PNOA),
    "pnoa-historico": ("wms", "https://www.ign.es/wms/pnoa-historico", PNOA),
    "mapa-raster": ("wmts", "https://www.ign.es/wmts/mapa-raster", IGN),
    "ign-base": ("wmts", "https://www.ign.es/wmts/ign-base", IGN),
    "mdt-wmts": ("wmts", "https://servicios.idee.es/wmts/mdt", IGN),
    "mdt-wms": ("wms", "https://servicios.idee.es/wms-inspire/mdt", IGN),
    "lidar": ("wms", "https://wms-mapa-lidar.idee.es/lidar", IGN),
    "primera-edicion": ("wmts", "https://www.ign.es/wmts/primera-edicion-mtn", IGN),
    "minutas": ("wms", "https://www.ign.es/wms/minutas-cartograficas", IGN),
    "unidades": ("wms", "https://www.ign.es/wms-inspire/unidades-administrativas", IGN),
    "ngbe": ("wms", "https://www.ign.es/wms-inspire/ngbe", IGN),
    "hidrografia": ("wms", "https://servicios.idee.es/wms-inspire/hidrografia", SCNE),
    "transportes": ("wms", "https://servicios.idee.es/wms-inspire/transportes", SCNE),
    "puertos-estado": ("wms", "https://geoserver.puertos.es/wms-inspire/puertos", PORTS),
    "camino": ("wms", "https://www.ign.es/wms-inspire/camino-santiago", CAMINO),
    "cuadriculas": ("wms", "https://www.ign.es/wms-inspire/cuadriculas", IGN),
    "geodesia": ("wms", "https://www.ign.es/wms-inspire/redes-geodesicas", IGN),
    "ocupacion": ("wms", "https://servicios.idee.es/wms-inspire/ocupacion-suelo", LAND),
    "ocupacion-historico": ("wms", "https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico", LAND),
    "mfe": ("wms", "https://iepnb.gob.es/geoserver/foto_fija_mfe/wms", MITECO),
    "rn2000": ("wms", "https://iepnb.gob.es/geoserver/RN2000/rn2000/wms", MITECO),
    "enp": ("wms", "https://iepnb.gob.es/geoserver/ENP/enp/wms", MITECO),
    "zi-q100": ("wms", ZI_WMS.format("Zi_laminas_q100"), MITECO),
    "zi-q500": ("wms", ZI_WMS.format("Zi_laminas_q500"), MITECO),
    "zi-zfp": ("wms", ZI_WMS.format("ZI_Laminas_ZFP"), MITECO),
    "inundacion": ("wms", "https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones", MITECO),
    "catastro": ("wms", "https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx", CATASTRO),
    "sigpac": ("wms", "https://sigpac-hubcloud.es/wms", FEGA),
    "geofisica": ("wms", "https://www.ign.es/wms-inspire/geofisica", IGN),
    "igme-1m": ("wms", IGME_WMS.format("IGME_Geologico_1M"), IGME),
    "igme-magna": ("wms", IGME_WMS.format("IGME_MAGNA_50"), IGME),
    "igme-geode": ("wms", IGME_WMS.format("IGME_Geode_50"), IGME),
    "igme-permeabilidad": ("wms", IGME_THEMES_WMS.format("Cartografia_Tematica/IGME_Permeabilidad_200"), IGME),
    "igme-qafi": ("wms", IGME_THEMES_WMS.format("BasesDatos/IGME_QAFI"), IGME),
    "sentinel": ("wms", "https://wms-satelites-historicos.idee.es/satelites-historicos", SENTINEL),
    "cartociudad": ("wms", "https://www.cartociudad.es/wms-inspire/direcciones-ccpp", SCNE),
    "ramsar": ("wms", IEPNB_WMS.format("convenio_internacional/RAMSAR"), MITECO),
    "mab": ("wms", IEPNB_WMS.format("convenio_internacional/MAB"), MITECO),
    "montes": ("wms", IEPNB_WMS.format("propiedad_montes"), MITECO),
    "vias-pecuarias": ("wms", IEPNB_WMS.format("vias_pecuarias/rgvp_2024"), MITECO),
    "incendios": ("wms", IEPNB_WMS.format("incendios_forestales/frec_incend_2006_2015"), MITECO),
    "dpmt": ("wms", "https://gis.miteco.gob.es/geoserver/costas/dominio_publico_maritimo_terrestre/wms", MITECO),
    "aguas-subterraneas": ("wms", "https://gis.miteco.gob.es/geoserver/agua/masas_aguasub_2027/wms", MITECO),
}

# Where scripts/check_layers.py draws a layer, a place it has data: [west, south, east, north].
CITY = [-3.715, 40.405, -3.685, 40.425]  # central Madrid, about 1:12,000 on a 640-pixel picture
TOWN = [-3.80, 40.36, -3.60, 40.49]  # Madrid, about 1:80,000
REGION = [-4.40, 40.20, -3.30, 40.90]  # the Sierra de Guadarrama to Madrid, about 1:450,000
FLOOD = [-0.45, 39.35, -0.30, 39.50]  # the Turia and the Albufera, Valencia
FARM = [-3.612, 40.503, -3.602, 40.509]  # farmland north of Madrid, about 1:3,000
CITY_SOUTH = [-3.705, 40.392, -3.665, 40.415]  # Atocha station, Madrid
BARAJAS = [-3.64, 40.44, -3.52, 40.54]  # Madrid's airport
PORT = [-0.36, 39.40, -0.26, 39.47]  # the port of Valencia
SERVICE_AREA = [-3.588, 41.187, -3.578, 41.192]  # on the A-1
SKI = [-3.45, 37.04, -3.34, 37.11]  # Sierra Nevada
MANCHA_WIDE = [-3.60, 38.90, -2.50, 39.50]  # the aquifers of La Mancha
MANCHA = [-2.105, 39.197, -2.095, 39.203]  # farmland in La Mancha, with CAP declarations, about 1:3,000
EBRO = [-0.95, 41.63, -0.83, 41.70]  # the Ebro at Zaragoza
COAST = [-0.345, 39.31, -0.285, 39.35]  # the beaches south of Valencia
GRANADA = [-4.60, 36.70, -2.80, 37.70]  # the province with the most earthquakes
DONANA = [-6.60, 36.85, -6.30, 37.10]  # the Guadalquivir marshes
GALICIA = [-9.40, 41.80, -6.70, 43.80]  # with several GNSS stations
# Where a PNOA year was flown (each covers part of Spain), as service probes found it; Madrid otherwise.
BARCELONA = [2.155, 41.38, 2.185, 41.40]
SEVILLA = [-6.0, 37.38, -5.97, 37.40]
A_CORUNA = [-8.42, 43.355, -8.39, 43.375]
BILBAO = [-2.945, 43.25, -2.915, 43.27]
PNOA_YEAR_VIEW = {2024: BARCELONA, 2022: SEVILLA, 2021: BARCELONA, 2019: SEVILLA, 2018: BARCELONA, 2016: SEVILLA,
                  2015: BARCELONA, 2013: SEVILLA, 2012: BARCELONA, 2010: A_CORUNA, 2008: A_CORUNA, 2007: BILBAO,
                  2005: A_CORUNA, 2004: SEVILLA}


def layer(id, service, name, label, icon, help_en, help_es, view, title=None, min_zoom=0):
    """A layer of the catalog: one command, one service layer.

    Args:
        id: The command id.
        service: A key of SERVICES.
        name: The layer's name in its service (service.layers lists them).
        label: The button or menu row: the official name, on one line (the command search matches it whole).
        icon: One of RustGIS's icons.
        help_en: The button's hover text.
        help_es: Its Spanish.
        view: Where scripts/check_layers.py draws it: a place it has data.
        title: The layer's name in the Layers pane (the label, by default).
        min_zoom: The zoom the service starts drawing at when its capabilities don't say so.
    """
    assert service in SERVICES, service
    return {
        "id": id, "service": service, "name": name, "label": label, "icon": icon, "help": help_en,
        "help_es": help_es, "view": view, "title": title or label, "min_zoom": min_zoom,
    }


PNOA_YEAR_EN = "The PNOA orthophoto mosaic of that year, from the IGN's historical orthophoto WMS. Each year covers only the areas flown that year."
PNOA_YEAR_ES = "El mosaico de ortofotos PNOA de ese año, del WMS de ortofotos históricas del IGN. Cada año cubre solo las zonas que se volaron ese año."
CORINE_EN = "CORINE Land Cover of that year in Spain. The service draws it from about 1:350,000."
CORINE_ES = "CORINE Land Cover de ese año en España. El servicio la dibuja desde 1:350.000 aprox."
SIOSE_EN = "The Land Cover Information System of Spain (SIOSE) of that year."
SIOSE_ES = "El Sistema de Información sobre Ocupación del Suelo de España (SIOSE) de ese año."
# Services that draw nothing past a scale without saying so in their capabilities: the zoom
# RustGIS reaches it at (its tiles of level z ask, at most, for 1:22,500 times 2^(15 - z) in Web
# Mercator). The scales are measured with GetMap requests, in the Web Mercator metres the services use.
SIGPAC_MIN_ZOOM = 16  # SIGPAC draws up to 1:12,000.
CATASTRO_MIN_ZOOM = 15  # Catastro's parcels, buildings and zoning: up to 1:24,000.
CATASTRO_ADDRESS_MIN_ZOOM = 14  # Its addresses: up to 1:55,000.

PNOA_LATEST = layer(
    "pnoa", "pnoa-ma", "OI.OrthoimageCoverage", "PNOA máxima actualidad", "raster_layer",
    "The latest PNOA orthophotos (National Plan for Aerial Orthophotography), with Sentinel-2 imagery at small scales. IGN WMTS.",
    "Las ortofotos más recientes del PNOA (Plan Nacional de Ortofotografía Aérea), con imágenes Sentinel-2 a escalas pequeñas. WMTS del IGN.",
    CITY,
)
MTN = layer(
    "mtn", "mapa-raster", "MTN", "Mapa Topográfico Nacional", "basemap",
    "The IGN's raster maps: the National Topographic Map (MTN25, MTN50) at large scales and the maps of Spain at small ones. IGN WMTS.",
    "La cartografía ráster del IGN: el Mapa Topográfico Nacional (MTN25, MTN50) a escalas grandes y los mapas de España a escalas pequeñas. WMTS del IGN.",
    TOWN,
)
PNOA_YEARS = [
    layer(f"pnoa-{y}", "pnoa-historico", f"PNOA{y}", f"PNOA {y}", "history", PNOA_YEAR_EN, PNOA_YEAR_ES,
          PNOA_YEAR_VIEW.get(y, CITY))
    for y in range(2024, 2003, -1)
]
FLIGHTS = [
    layer("vuelo-americano", "pnoa-historico", "AMS_1956-1957", "Vuelo americano (Serie B, 1956-1957)", "history",
          "Orthophotos of the American flight, series B (1956-1957): the oldest complete aerial coverage of Spain.",
          "Ortofotos del vuelo americano, serie B (1956-1957): la cobertura aérea completa más antigua de España.", CITY),
    layer("vuelo-interministerial", "pnoa-historico", "Interministerial_1973-1986", "Vuelo interministerial (1973-1986)", "history",
          "Orthophotos of the Interministerial flight (1973-1986). The IGN's service has them for part of Spain.",
          "Ortofotos del vuelo interministerial (1973-1986). El servicio del IGN las tiene para parte de España.", SEVILLA),
    layer("vuelo-nacional", "pnoa-historico", "Nacional_1981-1986", "Vuelo nacional (1981-1986)", "history",
          "Orthophotos of the National flight (1981-1986). The IGN's service has them for part of Spain.",
          "Ortofotos del vuelo nacional (1981-1986). El servicio del IGN las tiene para parte de España.", SEVILLA),
    layer("vuelo-olistat", "pnoa-historico", "OLISTAT", "OLISTAT (1997-1998)", "history",
          "Orthophotos of the OLISTAT flight (1997-1998), flown to survey olive groves.",
          "Ortofotos del vuelo OLISTAT (1997-1998), hecho para inventariar el olivar.", CITY),
    layer("vuelo-sigpac", "pnoa-historico", "SIGPAC", "Vuelo SIGPAC (1997-2003)", "history",
          "Orthophotos of the SIGPAC flight (1997-2003), flown for the register of agricultural parcels.",
          "Ortofotos del vuelo SIGPAC (1997-2003), hecho para el registro de parcelas agrícolas.", CITY),
]
SENTINEL_2 = [
    layer("sentinel2-verano", "sentinel", "SENTINEL.2026verano_432-1184", "Verano 2026: falso color natural", "raster_layer",
          "Sentinel-2 satellite mosaic of Spain in the summer of 2026, in near-natural colours (IGN).",
          "Mosaico de imágenes del satélite Sentinel-2 en el verano de 2026, en colores casi naturales (IGN).", REGION,
          title="Sentinel-2 verano 2026: falso color natural"),
    layer("sentinel2-invierno", "sentinel", "SENTINEL.2026invierno_432-1184", "Invierno 2026: falso color natural", "raster_layer",
          "Sentinel-2 satellite mosaic of Spain in the winter of 2026, in near-natural colours (IGN).",
          "Mosaico de imágenes del satélite Sentinel-2 en el invierno de 2026, en colores casi naturales (IGN).", REGION,
          title="Sentinel-2 invierno 2026: falso color natural"),
    layer("sentinel2-verano-infrarrojo", "sentinel", "SENTINEL.2026verano_843", "Verano 2026: falso color infrarrojo", "raster_layer",
          "Sentinel-2 satellite mosaic of Spain in the summer of 2026, in infrared: growing plants show in red (IGN).",
          "Mosaico de imágenes del satélite Sentinel-2 en el verano de 2026, en infrarrojo: la vegetación activa se ve en rojo (IGN).", REGION,
          title="Sentinel-2 verano 2026: falso color infrarrojo"),
]
IGN_BASE = [
    layer("ign-base", "ign-base", "IGNBaseTodo", "IGN Base", "basemap",
          "The IGN's base map: streets, roads, place names and features of the land.",
          "El mapa base del IGN: calles, carreteras, topónimos y elementos del terreno.", TOWN),
    layer("ign-base-gris", "ign-base", "IGNBase-gris", "IGN Base gris", "basemap",
          "The IGN's base map in grey, for data to stand out on.",
          "El mapa base del IGN en gris, para que destaquen los datos encima.", TOWN),
    layer("ign-base-simplificado", "ign-base", "IGNBaseSimplificado", "IGN Base simplificado", "basemap",
          "The IGN's base map, simplified, with fewer features.",
          "El mapa base del IGN simplificado, con menos elementos.", TOWN),
    layer("ign-base-orto", "ign-base", "IGNBaseOrto", "IGN Base para imagen", "label",
          "The IGN base map's streets and names on a transparent background, to lay over the PNOA.",
          "Las calles y los nombres del mapa base del IGN sobre fondo transparente, para ponerlos encima del PNOA.", TOWN),
]
RELIEF = [
    layer("relieve", "mdt-wmts", "Relieve", "Sombreado del relieve", "relief",
          "Hillshade from the IGN's digital terrain models.",
          "Sombreado del relieve a partir de los modelos digitales del terreno del IGN.", REGION),
    layer("mdt", "mdt-wmts", "EL.ElevationGridCoverage", "Modelo Digital del Terreno", "relief",
          "The IGN's digital terrain model, coloured by elevation.",
          "El modelo digital del terreno del IGN, coloreado por altitud.", REGION),
    layer("curvas-nivel", "mdt-wms", "EL.ContourLine", "Curvas de nivel", "line_layer",
          "Contour lines from the IGN's elevation service.",
          "Curvas de nivel del servicio de elevaciones del IGN.", TOWN),
    layer("puntos-acotados", "mdt-wms", "EL.SpotElevation", "Puntos acotados", "point_layer",
          "Spot heights from the IGN's elevation service.",
          "Puntos acotados del servicio de elevaciones del IGN.", CITY),
    layer("lidar", "lidar", "EL.GridCoverage", "Mapa LiDAR", "relief",
          "Shaded relief from the PNOA LiDAR flights, in fine detail.",
          "Relieve sombreado de los vuelos LiDAR del PNOA, con gran detalle.", TOWN),
]
OLD_MAPS = [
    layer("mtn50-primera-edicion", "primera-edicion", "mtn50-edicion1", "Primera edición MTN50", "history",
          "The first edition of the 1:50,000 National Topographic Map, begun in 1875.",
          "La primera edición del Mapa Topográfico Nacional 1:50.000, comenzada en 1875.", TOWN),
    layer("mtn25-primera-edicion", "primera-edicion", "mtn25-edicion1", "Primera edición MTN25", "history",
          "The first edition of the 1:25,000 National Topographic Map.",
          "La primera edición del Mapa Topográfico Nacional 1:25.000.", TOWN),
    layer("catastrones", "primera-edicion", "catastrones", "Minutas MTN50 (catastrones)", "history",
          "The field drafts of the MTN50 known as catastrones.",
          "Las minutas del MTN50 conocidas como catastrones.", TOWN),
    layer("planimetrias", "minutas", "Minutas", "Planimetrías (minutas cartográficas)", "history",
          "The IGN's cartographic drafts (planimetries), surveyed to make the first MTN50.",
          "Las minutas cartográficas del IGN (planimetrías), levantadas para hacer el primer MTN50.", TOWN),
]
BOUNDARIES = [
    layer("unidades-administrativas", "unidades", "AU.AdministrativeUnit", "Unidades administrativas", "polygon_layer",
          "Municipalities, provinces and autonomous communities, from the IGN's register of boundary lines.",
          "Municipios, provincias y comunidades autónomas, del registro de líneas límite del IGN.", REGION),
    layer("limites-administrativos", "unidades", "AU.AdministrativeBoundary", "Límites administrativos", "line_layer",
          "Administrative boundary lines.", "Las líneas límite administrativas.", REGION),
    layer("nombres-geograficos", "ngbe", "GN.GeographicalNames", "Nombres geográficos (NGBE)", "label",
          "Place names from the IGN's Basic Gazetteer of Spain (NGBE).",
          "Topónimos del Nomenclátor Geográfico Básico de España (NGBE) del IGN.", TOWN),
    layer("codigos-postales", "cartociudad", "codigo-postal", "Códigos postales", "label",
          "Postal code areas, from CartoCiudad.", "Las zonas de cada código postal, de CartoCiudad.", TOWN),
]
TRANSPORT = [
    layer("red-viaria", "transportes", "TN.RoadTransportNetwork.RoadLink", "Red viaria", "line_layer",
          "Roads, city streets and tracks of the National Cartographic System.",
          "Las carreteras, las calles y los caminos del Sistema Cartográfico Nacional.", TOWN),
    layer("red-ferroviaria", "transportes", "TN.RailTransportNetwork.RailwayLink", "Red ferroviaria", "line_layer",
          "Railway, metro and tram lines of the National Cartographic System.",
          "Las líneas de tren, metro y tranvía del Sistema Cartográfico Nacional.", TOWN),
    layer("estaciones-ferroviarias", "transportes", "TN.RailTransportNetwork.RailwayStationArea", "Estaciones de tren y metro", "polygon_layer",
          "Railway, metro and tram stations. Small on the map: zoom in to a town to see them.",
          "Las estaciones de tren, metro y tranvía. Son recintos pequeños: acércate a una ciudad para verlas.", CITY_SOUTH),
    layer("aeropuertos", "transportes", "TN.AirTransportNetwork.AerodromeArea", "Aeropuertos y aeródromos", "polygon_layer",
          "Airports, aerodromes and heliports. Small on the map: zoom in to see them.",
          "Los aeropuertos, aeródromos y helipuertos. Son recintos pequeños: acércate para verlos.", BARAJAS),
    layer("pistas-aterrizaje", "transportes", "TN.AirTransportNetwork.RunwayArea", "Pistas de aterrizaje", "polygon_layer",
          "Airport and aerodrome runways. Small on the map: zoom in to an airport to see them.",
          "Las pistas de los aeropuertos y aeródromos. Son recintos pequeños: acércate a un aeropuerto para verlas.", BARAJAS),
    layer("puertos", "transportes", "TN.WaterTransportNetwork.PortArea", "Puertos", "polygon_layer",
          "Ports and marinas. Small on the map: zoom in to the coast to see them.",
          "Los puertos comerciales, pesqueros y deportivos. Son recintos pequeños: acércate a la costa para verlos.", PORT),
    layer("puertos-zona-agua", "puertos-estado", "TN.WaterTransportNetwork.FairwayArea", "Puertos del Estado: zona de agua", "polygon_layer",
          "The water service area of the State's ports (Puertos del Estado).",
          "La zona de servicio en el agua de los puertos de interés general (Puertos del Estado).", PORT),
    layer("areas-servicio", "transportes", "TN.RoadTransportNetwork.RoadServiceArea", "Áreas de servicio de carretera", "polygon_layer",
          "Roadside service areas. Small on the map: zoom in to a road to see them.",
          "Las áreas de servicio de las carreteras. Son recintos pequeños: acércate a una carretera para verlas.", SERVICE_AREA),
    layer("telefericos", "transportes", "TN.CableTransportNetwork.CablewayLink", "Teleféricos y telesillas", "line_layer",
          "Cable cars, chairlifts and other cableways. Small on the map: zoom in to a ski resort to see them.",
          "Los teleféricos, telesillas y otros transportes por cable. Son líneas cortas: acércate a una estación de esquí para verlas.", SKI),
]
CAMINO_ES = "Las etapas del Camino de Santiago que reúne la FEAACS. Son una ayuda a la marcha, no un trazado definitivo."
CAMINO_EN = "Stages of the Camino de Santiago gathered by its Spanish federation (FEAACS). An aid for walkers, not a definitive route."
WAYS = [
    layer(id, "camino", name, label, "line_layer", CAMINO_EN, CAMINO_ES, view, title=f"Camino de Santiago: {label}")
    for id, name, label, view in (
        ("camino-frances", "camino_frances", "Camino Francés", [-4.65, 42.27, -4.40, 42.42]),
        ("caminos-norte", "caminos_norte", "Caminos del Norte", [-3.95, 43.36, -3.65, 43.55]),
        ("caminos-galicia", "caminos_galicia", "Caminos de Galicia", [-8.70, 42.75, -8.40, 42.95]),
        ("caminos-portugueses", "caminos_portugueses", "Caminos Portugueses", [-8.80, 41.95, -8.50, 42.15]),
        ("caminos-centro", "caminos_centro", "Caminos del Centro", [-4.25, 40.85, -3.95, 41.05]),
        ("caminos-andaluces", "caminos_andaluces", "Caminos Andaluces", [-6.15, 37.28, -5.85, 37.50]),
        ("caminos-sureste", "caminos_sureste", "Caminos del Sureste", [-2.05, 38.85, -1.65, 39.15]),
        ("caminos-este", "caminos_este", "Caminos del Este", [-6.00, 38.60, -0.20, 41.95]),
        ("caminos-nordeste", "caminos_nordeste", "Caminos del Nordeste", [-1.05, 41.55, -0.70, 41.78]),
        ("caminos-insulares", "caminos_insulares", "Caminos Insulares", [-15.75, 27.75, -15.45, 28.15]),
        ("caminos-francia", "caminos_francia", "Caminos en Francia", [-1.45, 43.00, -1.05, 43.30]),
    )
]
GRIDS = [
    layer("hojas-mtn25", "cuadriculas", "cuadricula-mtn25-actual", "Hojas del MTN25", "graticule",
          "The current sheets of the 1:25,000 National Topographic Map, with their numbers; Identify gives their names.",
          "Las hojas actuales del Mapa Topográfico Nacional 1:25.000, con su número; Identificar da su nombre.", REGION),
    layer("hojas-mtn50", "cuadriculas", "cuadricula-mtn50-actual", "Hojas del MTN50", "graticule",
          "The current sheets of the 1:50,000 National Topographic Map, with their numbers; Identify gives their names.",
          "Las hojas actuales del Mapa Topográfico Nacional 1:50.000, con su número; Identificar da su nombre.", REGION),
]
GEODESY = [
    layer("red-ergnss", "geodesia", "RED_ERGNSS", "Red ERGNSS", "point_layer",
          "The IGN's permanent GNSS reference stations.",
          "Las estaciones permanentes de referencia GNSS del IGN.", GALICIA),
    layer("red-regente", "geodesia", "RED_REGENTE", "Red REGENTE", "point_layer",
          "The national geodetic network by space techniques (REGENTE).",
          "La Red Geodésica Nacional por Técnicas Espaciales (REGENTE).", REGION),
    layer("red-roi", "geodesia", "RED_ROI", "Red de Orden Inferior (ROI)", "point_layer",
          "The lower-order geodetic network: the triangulation pillars.",
          "La Red de Orden Inferior: los vértices geodésicos.", REGION),
    layer("red-rednap", "geodesia", "RED_NAP", "Red de nivelación (REDNAP)", "line_layer",
          "The high-precision levelling network (REDNAP).",
          "La Red Española de Nivelación de Alta Precisión (REDNAP).", REGION),
]
LAND_COVER = [
    layer("cubierta-terrestre", "ocupacion", "LC.LandCoverSurfaces", "Cubierta terrestre", "polygon_layer",
          "Land cover: CORINE Land Cover 2018 at small scales, SIOSE 2014 from 1:50,000 and high-resolution SIOSE 2017 from 1:10,000.",
          "Cubierta terrestre: CORINE Land Cover 2018 a escalas pequeñas, SIOSE 2014 desde 1:50.000 y SIOSE de Alta Resolución 2017 desde 1:10.000.", TOWN),
    layer("usos-suelo", "ocupacion", "LU.ExistingLandUse", "Usos del suelo", "polygon_layer",
          "Land use in the HILUCS classes, from the same CORINE and SIOSE data by scale.",
          "Usos del suelo en las clases HILUCS, de los mismos datos CORINE y SIOSE según la escala.", TOWN),
]
CORINE = [
    layer(f"corine-{y}", "ocupacion-historico", f"corine{y}", f"CORINE Land Cover {y}", "history", CORINE_EN, CORINE_ES, TOWN)
    for y in (2018, 2012, 2006, 2000, 1990)
]
SIOSE = [
    layer(f"siose-{y}", "ocupacion-historico", f"siose{y}", f"SIOSE {y}", "history", SIOSE_EN, SIOSE_ES, TOWN)
    for y in (2014, 2011, 2009, 2005)
]
FOREST = [
    layer("mfe-formaciones-arboladas", "mfe", "ff_form_arbolada", "Formaciones arboladas", "polygon_layer",
          "Wooded formations of the Forest Map of Spain 1:25,000 (MFE25, the base of the Fourth National Forest Inventory).",
          "Formaciones arboladas del Mapa Forestal de España 1:25.000 (MFE25, base del Cuarto Inventario Forestal Nacional).",
          REGION, title="Mapa Forestal: formaciones arboladas"),
    layer("mfe-tipo-bosque", "mfe", "ff_tipo_bosque", "Tipo de bosque", "polygon_layer",
          "Forest types of the Forest Map of Spain 1:25,000.", "Tipos de bosque del Mapa Forestal de España 1:25.000.",
          REGION, title="Mapa Forestal: tipo de bosque"),
    layer("mfe-usos", "mfe", "ff_uso", "Usos forestales", "polygon_layer",
          "Land uses of the Forest Map of Spain 1:25,000.", "Usos del suelo del Mapa Forestal de España 1:25.000.",
          REGION, title="Mapa Forestal: usos"),
    layer("montes-propiedad", "montes", "propiedad_montes_2025", "Propiedad de los montes (2025)", "polygon_layer",
          "Who owns the forests: public (the State, the autonomous communities, municipalities) or private (individuals, companies, commons).",
          "De quién son los montes: públicos (del Estado, de las comunidades autónomas, de los municipios) o privados (de particulares, de sociedades, vecinales en mano común).", REGION),
]
PROTECTED = [
    layer("red-natura-2000", "rn2000", "rn2000", "Red Natura 2000", "polygon_layer",
          "The Natura 2000 network: Sites of Community Importance and Special Protection Areas for birds.",
          "La Red Natura 2000: Lugares de Importancia Comunitaria y Zonas de Especial Protección para las Aves.", REGION),
    layer("espacios-naturales-protegidos", "enp", "enp", "Espacios Naturales Protegidos", "polygon_layer",
          "Protected natural areas: national and natural parks, reserves, natural monuments and other kinds.",
          "Los espacios naturales protegidos: parques nacionales y naturales, reservas, monumentos naturales y otras figuras.", REGION),
    layer("humedales-ramsar", "ramsar", "RAMSAR", "Humedales Ramsar", "polygon_layer",
          "Wetlands of international importance under the Ramsar Convention.",
          "Los humedales de importancia internacional del Convenio de Ramsar.", DONANA),
    layer("reservas-biosfera", "mab", "MAB", "Reservas de la Biosfera", "polygon_layer",
          "Biosphere reserves of UNESCO's Man and the Biosphere (MAB) programme.",
          "Las reservas del programa Persona y Biosfera (MAB) de la UNESCO.", DONANA),
]
WATER = [
    layer("red-hidrografica", "hidrografia", "HY.Network", "Red hidrográfica", "line_layer",
          "Rivers and streams of the IGN's hydrography.", "Ríos y arroyos de la hidrografía del IGN.", TOWN),
    layer("masas-agua", "hidrografia", "HY.PhysicalWaters.Waterbodies", "Masas de agua", "polygon_layer",
          "Lakes, reservoirs and other bodies of water.", "Lagos, embalses y otras masas de agua.", FLOOD),
    layer("humedales", "hidrografia", "HY.PhysicalWaters.Wetland", "Humedales", "polygon_layer",
          "Wetlands and land that floods from time to time.", "Los humedales y las zonas encharcables.", DONANA),
    layer("cuencas", "hidrografia", "HY.PhysicalWaters.Catchments", "Cuencas hidrográficas", "polygon_layer",
          "River basins, and their sub-basins closer in.", "Las cuencas de los ríos y, al acercarte, sus subcuencas.", REGION),
    layer("aguas-subterraneas", "aguas-subterraneas", "masas_aguasub_2027", "Masas de agua subterránea (2022-2027)", "polygon_layer",
          "Groundwater bodies of the 2022-2027 river basin plans.",
          "Las masas de agua subterránea de los planes hidrológicos 2022-2027.", MANCHA_WIDE),
]
FLOODS = [
    layer("zonas-inundables-100", "zi-q100", "Zi_laminas_q100", "Zonas inundables T=100 años", "polygon_layer",
          "Areas rivers flood with a 100-year return period (National Flood Zone Mapping System, SNCZI).",
          "Zonas que inundan los ríos con un periodo de retorno de 100 años (Sistema Nacional de Cartografía de Zonas Inundables, SNCZI).", FLOOD),
    layer("zonas-inundables-500", "zi-q500", "Zi_laminas_q500", "Zonas inundables T=500 años", "polygon_layer",
          "Areas rivers flood with a 500-year return period (SNCZI).",
          "Zonas que inundan los ríos con un periodo de retorno de 500 años (SNCZI).", FLOOD),
    layer("zona-flujo-preferente", "zi-zfp", "ZI_Laminas_ZFP", "Zona de flujo preferente", "polygon_layer",
          "Rivers' preferential flow zone, where floods run deepest and fastest (SNCZI).",
          "La zona de flujo preferente de los ríos, donde las avenidas son más profundas y rápidas (SNCZI).", FLOOD),
    layer("inundacion-fluvial-10", "inundacion", "NZ.Flood.FluvialT10", "Inundación fluvial T=10 años", "polygon_layer",
          "Water depth where rivers flood with a 10-year return period, in the areas of significant flood risk (ARPSI).",
          "Calado del agua donde inundan los ríos con un periodo de retorno de 10 años, en las áreas de riesgo significativo (ARPSI).", EBRO),
    layer("inundacion-fluvial-100", "inundacion", "NZ.Flood.FluvialT100", "Inundación fluvial T=100 años", "polygon_layer",
          "Water depth where rivers flood with a 100-year return period, in the areas of significant flood risk (ARPSI).",
          "Calado del agua donde inundan los ríos con un periodo de retorno de 100 años, en las áreas de riesgo significativo (ARPSI).", EBRO),
    layer("inundacion-fluvial-500", "inundacion", "NZ.Flood.FluvialT500", "Inundación fluvial T=500 años", "polygon_layer",
          "Water depth where rivers flood with a 500-year return period, in the areas of significant flood risk (ARPSI).",
          "Calado del agua donde inundan los ríos con un periodo de retorno de 500 años, en las áreas de riesgo significativo (ARPSI).", EBRO),
    layer("inundacion-marina-100", "inundacion", "NZ.Flood.MarinaT100", "Inundación marina T=100 años", "polygon_layer",
          "Water depth where the sea floods the coast with a 100-year return period, in the areas of significant flood risk (ARPSI).",
          "Calado del agua donde el mar inunda la costa con un periodo de retorno de 100 años, en las áreas de riesgo significativo (ARPSI).", COAST),
    layer("inundacion-marina-500", "inundacion", "NZ.Flood.MarinaT500", "Inundación marina T=500 años", "polygon_layer",
          "Water depth where the sea floods the coast with a 500-year return period, in the areas of significant flood risk (ARPSI).",
          "Calado del agua donde el mar inunda la costa con un periodo de retorno de 500 años, en las áreas de riesgo significativo (ARPSI).", COAST),
]
FIRES = [
    layer("incendios-forestales", "incendios", "frec_incend_2006_2015", "Incendios 2006-2015", "polygon_layer",
          "How many forest fires each municipality had from 2006 to 2015, small outbreaks included (MITECO).",
          "Cuántos incendios forestales hubo en cada municipio de 2006 a 2015, contando los conatos (MITECO).", REGION,
          title="Frecuencia de incendios forestales 2006-2015"),
]
PUBLIC_DOMAIN = [
    layer("vias-pecuarias", "vias-pecuarias", "rgvp_2024", "Vías pecuarias (2024)", "line_layer",
          "Drovers' roads by kind. No data in Galicia, Asturias, the Balearic or the Canary Islands, and little in Catalonia.",
          "Las cañadas, cordeles, veredas y coladas. Sin datos en Galicia, Asturias, Baleares ni Canarias, y pocos en Cataluña.", REGION),
    layer("dominio-maritimo-terrestre", "dpmt", "dominio_publico_maritimo_terrestre", "Dominio público marítimo-terrestre", "line_layer",
          "Boundary lines of the public coastal domain, the seashore and the protection easement, approved or provisional.",
          "Los límites del dominio público marítimo-terrestre, la ribera del mar y la servidumbre de protección, aprobados o provisionales.", COAST),
]
CADASTRE = [
    layer("catastro-parcelas", "catastro", "CP.CadastralParcel", "Parcelas catastrales", "polygon_layer",
          "Cadastral parcels with their references, from the Directorate General for the Cadastre (INSPIRE). Drawn from about 1:24,000.",
          "Las parcelas catastrales con su referencia, de la Dirección General del Catastro (INSPIRE). Se dibujan desde 1:24.000 aprox.",
          CITY, title="Catastro: parcelas", min_zoom=CATASTRO_MIN_ZOOM),
    layer("catastro-edificios", "catastro", "BU.Building", "Edificios", "polygon_layer",
          "Buildings in the cadastre. Drawn from about 1:24,000.", "Los edificios del catastro. Se dibujan desde 1:24.000 aprox.",
          CITY, title="Catastro: edificios", min_zoom=CATASTRO_MIN_ZOOM),
    layer("catastro-direcciones", "catastro", "AD.Address", "Direcciones", "point_layer",
          "Addresses (house numbers) in the cadastre. Drawn from about 1:55,000.",
          "Las direcciones (números de portal) del catastro. Se dibujan desde 1:55.000 aprox.",
          CITY, title="Catastro: direcciones", min_zoom=CATASTRO_ADDRESS_MIN_ZOOM),
    layer("catastro-zonificacion", "catastro", "CP.CadastralZoning", "Zonificación catastral", "polygon_layer",
          "Cadastral zoning: urban blocks and rural polygons. Drawn from about 1:24,000.",
          "La zonificación catastral: manzanas urbanas y polígonos rústicos. Se dibuja desde 1:24.000 aprox.",
          CITY, title="Catastro: zonificación", min_zoom=CATASTRO_MIN_ZOOM),
]
SIGPAC = [
    layer("sigpac-recintos", "sigpac", "AU.Sigpac:recinto", "Recintos SIGPAC", "polygon_layer",
          "The parcels (recintos) of SIGPAC, the Geographic Information System of Agricultural Parcels (FEGA). Drawn from about 1:12,000.",
          "Los recintos del SIGPAC, el Sistema de Información Geográfica de Parcelas Agrícolas (FEGA). Se dibujan desde 1:12.000 aprox.",
          FARM, min_zoom=SIGPAC_MIN_ZOOM),
    layer("sigpac-cultivo-declarado", "sigpac", "AU.Sigpac:cultivo_declarado", "Cultivo declarado", "polygon_layer",
          "Crops declared in the latest campaign's CAP aid applications (FEGA). Drawn from about 1:12,000.",
          "Los cultivos declarados en las solicitudes de ayudas de la PAC de la última campaña (FEGA). Se dibujan desde 1:12.000 aprox.",
          MANCHA, title="SIGPAC: cultivo declarado", min_zoom=SIGPAC_MIN_ZOOM),
]
EARTHQUAKES = [
    layer("terremotos-ultimo-ano", "geofisica", "Ultimos365dias", "Terremotos últimos 365 días", "point_layer",
          "Earthquakes of the last 365 days, of magnitude 1.5 or more, or smaller ones that were felt.",
          "Los terremotos de los últimos 365 días, de magnitud 1,5 o más, o menores si se sintieron.", GRANADA),
    layer("terremotos-catalogo", "geofisica", "NZ.ObservedEvent", "Catálogo de terremotos", "point_layer",
          "The IGN's earthquake catalogue, from 1370 to today. It is slow to draw for the whole country.",
          "El catálogo de terremotos del IGN, desde 1370 hasta hoy. Tarda en dibujarse para todo el país.", GRANADA),
    layer("peligrosidad-sismica", "geofisica", "HazardArea2015.PGA475_p", "Peligrosidad sísmica 2015 (PGA 475)", "polygon_layer",
          "Seismic hazard map of 2015: peak ground acceleration (PGA) for a 475-year return period.",
          "Mapa de peligrosidad sísmica de 2015: aceleración máxima del suelo (PGA) para un periodo de retorno de 475 años.", GRANADA),
    layer("fallas-cuaternario", "igme-qafi", "3", "Fallas activas en el Cuaternario (QAFI)", "line_layer",
          "Faults with geological evidence of activity in the last 2.6 million years: the IGME's QAFI database.",
          "Las fallas con pruebas geológicas de actividad en los últimos 2,6 millones de años: la base de datos QAFI del IGME.", GRANADA),
]
GEOLOGY = [
    layer("mapa-geologico-1m", "igme-1m", "0", "Mapa geológico 1:1.000.000", "polygon_layer",
          "The geological map of Spain at 1:1,000,000: lithologies (IGME).",
          "El mapa geológico de España a 1:1.000.000: litologías (IGME).", REGION),
    layer("magna-50", "igme-magna", "0", "MAGNA 50", "polygon_layer",
          "Lithologies of MAGNA, the 1:50,000 geological map of Spain (IGME).",
          "Las litologías del MAGNA, el mapa geológico de España a 1:50.000 (IGME).", TOWN, title="MAGNA 50: litologías"),
    layer("geode-50", "igme-geode", "1", "GEODE 1:50.000", "polygon_layer",
          "Geological units of GEODE, the IGME's continuous digital geological map at 1:50,000.",
          "Las unidades geológicas del GEODE, la cartografía geológica digital continua del IGME a 1:50.000.",
          TOWN, title="GEODE: unidades geológicas"),
    layer("permeabilidad-200", "igme-permeabilidad", "0", "Permeabilidad 1:200.000", "polygon_layer",
          "How easily water goes through the ground, from very low to very high, at 1:200,000 (IGME).",
          "Con qué facilidad pasa el agua por el terreno, de muy baja a muy alta, a 1:200.000 (IGME).", TOWN,
          title="Mapa de permeabilidad 1:200.000"),
]

LAYERS = (
    [PNOA_LATEST, MTN] + PNOA_YEARS + FLIGHTS + SENTINEL_2 + IGN_BASE + RELIEF + OLD_MAPS + BOUNDARIES + TRANSPORT + WAYS + GRIDS + GEODESY + LAND_COVER + CORINE
    + SIOSE + FOREST + PROTECTED + WATER + FLOODS + FIRES + PUBLIC_DOMAIN + CADASTRE + SIGPAC + GEOLOGY + EARTHQUAKES
)
IDS = [lay["id"] for lay in LAYERS]

# The tab's own text, English: Spanish.
TAB_ES = {
    "Spain": "España",
    "Imagery": "Imágenes",
    "Maps": "Mapas",
    "Territory": "Territorio",
    "Environment": "Medio ambiente",
    "Natural hazards": "Riesgos naturales",
    "PNOA by year": "PNOA por años",
    "PNOA orthophotos of past years.": "Ortofotos PNOA de años anteriores.",
    "Historical flights": "Vuelos históricos",
    "Orthophotos of national flights from 1956 to 2003.": "Ortofotos de vuelos nacionales de 1956 a 2003.",
    "The IGN's base maps.": "Los mapas base del IGN.",
    "Satellite mosaics of the whole country, by season (IGN).": "Mosaicos de satélite de todo el país, por estaciones (IGN).",
    "Public domain": "Dominio público",
    "Drovers' roads and the boundaries of the public coastal domain (MITECO).": "Vías pecuarias y deslindes del dominio público marítimo-terrestre (MITECO).",
    "Relief": "Relieve",
    "Hillshade, terrain model, contours and LiDAR.": "Sombreado, modelo del terreno, curvas de nivel y LiDAR.",
    "Historical maps": "Cartografía histórica",
    "First editions of the National Topographic Map and its drafts.": "Primeras ediciones del Mapa Topográfico Nacional y sus minutas.",
    "Boundaries and names": "Límites y nombres",
    "Administrative units, boundaries, place names and postal codes.": "Unidades administrativas, límites, topónimos y códigos postales.",
    "Transport": "Transportes",
    "Roads, railways, stations, airports, ports and cableways.": "Carreteras, ferrocarriles, estaciones, aeropuertos, puertos y teleféricos.",
    "The ways to Santiago, by region (IGN and FEAACS).": "Los caminos a Santiago, por zonas (IGN y FEAACS).",
    "Grids and geodesy": "Cuadrículas y geodesia",
    "Sheets of the National Topographic Map and geodetic networks.": "Hojas del Mapa Topográfico Nacional y redes geodésicas.",
    "Land cover": "Ocupación del suelo",
    "Land cover and land use: SIOSE and CORINE Land Cover.": "Cubierta y usos del suelo: SIOSE y CORINE Land Cover.",
    "Forest Map": "Mapa Forestal",
    "The Forest Map of Spain 1:25,000 and forest ownership (MITECO).": "El Mapa Forestal de España 1:25.000 y la propiedad de los montes (MITECO).",
    "Protected areas": "Espacios protegidos",
    "Natura 2000, protected natural areas, Ramsar wetlands and biosphere reserves (MITECO).": "Red Natura 2000, espacios naturales protegidos, humedales Ramsar y Reservas de la Biosfera (MITECO).",
    "Water": "Agua",
    "Rivers, bodies of water, wetlands, river basins and groundwater.": "Ríos, masas de agua, humedales, cuencas y aguas subterráneas.",
    "Floods": "Inundaciones",
    "Flood zones and water depths, from rivers and the sea (MITECO).": "Zonas inundables y calados, de los ríos y del mar (MITECO).",
    "Cadastre": "Catastro",
    "Cadastral parcels, buildings, addresses and zoning.": "Parcelas, edificios, direcciones y zonificación del catastro.",
    "Agricultural parcels and declared crops (FEGA).": "Recintos agrícolas y cultivos declarados (FEGA).",
    "Geology": "Geología",
    "The IGME's geological and permeability maps.": "Los mapas geológicos y de permeabilidad del IGME.",
    "Earthquakes": "Terremotos",
    "Recent and catalogued earthquakes, seismic hazard (IGN) and active faults (IGME).": "Terremotos recientes y catalogados, peligrosidad sísmica (IGN) y fallas activas (IGME).",
}

# The messages src/lib.rs words with `req.tr`, English: Spanish.
MESSAGES_ES = {
    "{name} added. Source: {credit}.": "Añadida: {name}. Fuente: {credit}.",
    "It shows from about 1:{scale}: zoom in to see it.": "Se ve desde 1:{scale} aprox.: acerca el mapa para verla.",
    "Zoom in to 1:1,000 or closer before you identify a parcel or a building: from farther out, the reference may be the next one's.":
        "Acércate a 1:1.000 o más antes de consultar una parcela o un edificio: desde lejos, la referencia puede ser la de al lado.",
    "Couldn't add {name}: {error}": "No se pudo añadir {name}: {error}",
}


def ids(layers):
    return [lay["id"] for lay in layers]


def menu(label, icon, help, items, layout=None):
    """A dropdown of commands. Only one level: the registry's checks refuse a menu in a menu."""
    assert 1 <= len(items) <= 32 and all(i in IDS for i in items), label
    m = {"menu": label, "icon": icon, "help": help, "items": items}
    if layout:
        m["layout"] = layout
    return m


# By theme, not by agency: a layer is looked for by what it shows. The two most used are the large
# buttons; the rest are small, or the tab is wider than a 1440-pixel window.
TAB = {
    "label": "Spain",
    "groups": [
        {
            "label": "Imagery",
            "items": [
                "pnoa",
                menu("PNOA by year", "history", "PNOA orthophotos of past years.", ids(PNOA_YEARS), "small"),
                menu("Historical flights", "picture", "Orthophotos of national flights from 1956 to 2003.", ids(FLIGHTS), "small"),
                menu("Sentinel-2", "raster_layer", "Satellite mosaics of the whole country, by season (IGN).", ids(SENTINEL_2), "small"),
            ],
        },
        {
            "label": "Maps",
            "items": [
                "mtn",
                menu("IGN Base", "basemap", "The IGN's base maps.", ids(IGN_BASE), "small"),
                menu("Relief", "relief", "Hillshade, terrain model, contours and LiDAR.", ids(RELIEF), "small"),
                menu("Historical maps", "history", "First editions of the National Topographic Map and its drafts.", ids(OLD_MAPS), "small"),
            ],
        },
        {
            "label": "Territory",
            "layout": "small",
            "items": [
                menu("Cadastre", "polygon_layer", "Cadastral parcels, buildings, addresses and zoning.", ids(CADASTRE)),
                menu("SIGPAC", "polygon_layer", "Agricultural parcels and declared crops (FEGA).", ids(SIGPAC)),
                menu("Boundaries and names", "label", "Administrative units, boundaries, place names and postal codes.", ids(BOUNDARIES)),
                menu("Transport", "line_layer", "Roads, railways, stations, airports, ports and cableways.", ids(TRANSPORT)),
                menu("Camino de Santiago", "directions", "The ways to Santiago, by region (IGN and FEAACS).", ids(WAYS)),
                menu("Grids and geodesy", "graticule", "Sheets of the National Topographic Map and geodetic networks.", ids(GRIDS) + ids(GEODESY)),
            ],
        },
        {
            "label": "Environment",
            "layout": "small",
            "items": [
                menu("Land cover", "unique", "Land cover and land use: SIOSE and CORINE Land Cover.",
                     ids(LAND_COVER) + ids(CORINE) + ids(SIOSE)),
                menu("Forest Map", "polygon_layer", "The Forest Map of Spain 1:25,000 and forest ownership (MITECO).", ids(FOREST)),
                menu("Protected areas", "polygon_layer", "Natura 2000, protected natural areas, Ramsar wetlands and biosphere reserves (MITECO).", ids(PROTECTED)),
                menu("Water", "line_layer", "Rivers, bodies of water, wetlands, river basins and groundwater.", ids(WATER)),
                menu("Geology", "project_layers", "The IGME's geological and permeability maps.", ids(GEOLOGY)),
                menu("Public domain", "line_layer", "Drovers' roads and the boundaries of the public coastal domain (MITECO).", ids(PUBLIC_DOMAIN)),
            ],
        },
        {
            "label": "Natural hazards",
            "layout": "small",
            "items": [
                menu("Floods", "buffer", "Flood zones and water depths, from rivers and the sea (MITECO).", ids(FLOODS)),
                menu("Earthquakes", "proportional", "Recent and catalogued earthquakes, seismic hazard (IGN) and active faults (IGME).", ids(EARTHQUAKES)),
                "incendios-forestales",
            ],
        },
    ],
}

PARAMS = '{"name"?: text (the layer\'s name in the Layers pane; the official one by default)}'


def manifest():
    """plugin.json, as an object."""
    assert len(set(IDS)) == len(IDS), "repeated command ids"
    commands = [
        {"id": lay["id"], "label": lay["label"], "help": lay["help"], "icon": lay["icon"], "params": PARAMS}
        for lay in LAYERS
    ]
    es = {HEADER["description"]: DESCRIPTION_ES}
    for lay in LAYERS:
        es[lay["help"]] = lay["help_es"]
    es.update(TAB_ES)
    es.update(MESSAGES_ES)
    return dict(HEADER, commands=commands, tab=TAB, i18n={"es": es})


def rs(s):
    """A Rust string literal."""
    return json.dumps(s, ensure_ascii=False)


def catalog_rs():
    """src/catalog.rs."""
    keys = list(SERVICES)
    out = [
        "//! Generated by scripts/generate.py from its tables: edit them, never this file.",
        "",
        "use crate::{Layer, Service};",
        "",
        "#[rustfmt::skip] // A table, one service a line.",
        "pub const SERVICES: &[Service] = &[",
    ]
    for key, (kind, url, credit) in SERVICES.items():
        out.append(
            f"    Service {{ key: {rs(key)}, kind: {rs(kind)}, url: {rs(url)}, credit: {rs(credit)} }},"
        )
    out += ["];", "", "#[rustfmt::skip] // A table, one layer a line.", "pub const LAYERS: &[Layer] = &["]
    for lay in LAYERS:
        out.append(
            f"    Layer {{ id: {rs(lay['id'])}, service: {keys.index(lay['service'])}, name: {rs(lay['name'])}, "
            f"title: {rs(lay['title'])}, min_zoom: {lay['min_zoom']} }},"
        )
    out += ["];", ""]
    return "\n".join(out)


def checks_json():
    """scripts/layers.json: what scripts/check_layers.py adds and draws."""
    return [
        {"id": lay["id"], "type": SERVICES[lay["service"]][0], "url": SERVICES[lay["service"]][1],
         "layer": lay["name"],
         "title": lay["title"], "view": lay["view"], "minZoom": lay["min_zoom"]}
        for lay in LAYERS
    ]


def readme_table():
    """The README's layer table, by the tab's groups and menus, in Spanish."""
    by_id = {lay["id"]: lay for lay in LAYERS}
    out = []
    for group in TAB["groups"]:
        rows = []
        for item in group["items"]:
            menu_label, entries = ("Botón", [item]) if isinstance(item, str) else (TAB_ES.get(item["menu"], item["menu"]), item["items"])
            for i in entries:
                if i not in by_id:
                    continue
                lay = by_id[i]
                svc = SERVICES[lay["service"]]
                rows.append(f"| {menu_label} | {lay['title']} | `{lay['name']}` | {svc[1]} |")
        if rows:
            out += [f"### {TAB_ES.get(group['label'], group['label'])}", "",
                    "| Menú | Capa | Capa del servicio | Servicio |", "| --- | --- | --- | --- |", *rows, ""]
    return "\n".join(out)


def write_readme_table():
    """Replaces the README's table between its two markers, when the README has them."""
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    start, end = "<!-- capas: generado por scripts/generate.py -->", "<!-- /capas -->"
    text = readme.read_text(encoding="utf-8")
    if start in text and end in text:
        head, rest = text.split(start, 1)
        tail = rest.split(end, 1)[1]
        readme.write_text(f"{head}{start}\n\n{readme_table()}\n{end}{tail}", encoding="utf-8")


def main():
    write_readme_table()
    (ROOT / "plugin.json").write_text(json.dumps(manifest(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "src" / "catalog.rs").write_text(catalog_rs(), encoding="utf-8")
    (ROOT / "scripts" / "layers.json").write_text(json.dumps(checks_json(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(LAYERS)} layers from {len(SERVICES)} services")


if __name__ == "__main__":
    main()

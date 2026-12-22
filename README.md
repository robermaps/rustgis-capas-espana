# Capas de España

Un plugin de [RustGIS](https://github.com/opengeos/RustGIS) que añade una pestaña **España** a la
cinta con las principales capas WMS y WMTS públicas de España: ortofotos PNOA actuales e
históricas, el Mapa Topográfico Nacional, relieve, ocupación del suelo (SIOSE, CORINE), el Mapa
Forestal, Red Natura 2000, zonas inundables, transportes, el Camino de Santiago, Catastro, SIGPAC,
códigos postales, imágenes Sentinel-2, geología, terremotos y más. Los datos son
del IGN, el Sistema Cartográfico Nacional, el MITECO, la Dirección General del Catastro, el FEGA,
Puertos del Estado y el IGME.

También está preparado para trabajar con **agentes de IA**: lleva una skill que les enseña a usar
las capas, dentro de RustGIS o a través de MCP ([más abajo](#con-agentes-de-ia-mcp)).

*English below.*

## Instalación

Necesita RustGIS 0.11.0 o posterior. Funciona en la app de escritorio, en la versión web
([web.rustgis.app](https://web.rustgis.app)) y en `rustgis-cli`. Descarga
`capas-espana-0.2.1.rgplugin` de las
[versiones publicadas](https://github.com/robermaps/rustgis-capas-espana/releases) e instálalo:

- **Desde un archivo:** *Plugins › Plugin Manager › Settings › Install From File…* y elige
  `capas-espana-0.2.1.rgplugin` (o arrastra el archivo a la ventana).
- **Desde la línea de órdenes:** `rustgis-cli plugins install capas-espana-0.2.1.rgplugin`

RustGIS pide permiso para que el plugin **edite el proyecto** (añadir capas) y **use la
red** (leer las capacidades de los servicios). En la versión web es el propio plugin quien lee las
capacidades, porque ahí RustGIS no las descarga por su cuenta.

## Uso

Cada botón o fila de menú añade una capa con el servicio completo, como *Añadir capa de servicio*:
con su leyenda en el panel de capas, *Identificar* (GetFeatureInfo) en las WMS y las escalas a las
que el servicio la dibuja. La capa se llama con su nombre oficial.

- **Créditos.** RustGIS no deja que un servicio añadido así lleve línea de créditos, así que el
  plugin dice de dónde es cada capa en la barra de estado al añadirla. **Cita la fuente si publicas
  un mapa** (lista más abajo).
- **Capas que solo se ven de cerca.** CORINE, Catastro, SIGPAC y algunas otras solo se dibujan a
  partir de cierta escala. Si el mapa está más lejos, el plugin añade la capa sin mover el mapa y
  avisa: *«Se ve desde 1:12.000 aprox.: acerca el mapa para verla.»*
- **Consultar una parcela o un edificio.** Acércate a 1:1.000 o más antes de usar *Identificar*
  sobre el Catastro: RustGIS pregunta por el píxel que señalas y, desde lejos, puede caer en la
  finca de al lado. Navarra y el País Vasco tienen catastro propio: ahí estas capas salen vacías.
- **Inundaciones con calado.** Las capas *Inundación fluvial* e *Inundación marina* dan la
  profundidad del agua en metros con *Identificar*. Si el resultado es 0, negativo o un número
  enorme (3,4·10³⁸), no es una profundidad: ahí no hay calado cartografiado.
- **PNOA por años y vuelos históricos.** Cada año del PNOA cubre solo las zonas que se volaron ese
  año, y los vuelos interministerial y nacional no cubren toda España: si no ves nada, la zona no
  tiene foto de ese año.
- **Vías pecuarias.** El servicio no tiene datos en Galicia, Asturias, Baleares ni Canarias, y pocos
  en Cataluña: que no salga una vía no quiere decir que no la haya.

En un script o en la consola de RustGIS, cada capa es un comando: `plugin:capas-espana/pnoa`,
`plugin:capas-espana/catastro-parcelas`… Admiten `{"name": "…"}` para darle otro nombre a la capa.

## Con agentes de IA (MCP)

El plugin incluye una [skill](skills/mapas-de-espana/SKILL.md), `mapas-de-espana`: una guía que le
dice a la IA qué capa usar para cada cosa, en qué orden y a qué escala, cómo consultar un punto,
qué servicios dan también polígonos para calcular superficies y qué fuente citar. Se instala con el
plugin y no hay que configurarla:

- **En RustGIS**, el asistente de IA la lee cuando una petición la necesita.
- **Desde otra aplicación** (Claude, por ejemplo), con el servidor MCP de RustGIS, donde aparece
  como el *prompt* `capas-espana:mapas-de-espana`. Para que el agente pueda ejecutar los comandos de
  los plugins hay que darle acceso completo: `rustgis-cli mcp --access full`.

El buscador de comandos de RustGIS no lista por MCP las capas de los plugins. Si el agente no las
encuentra, pídele que lea esa skill. Por ejemplo: *«Con la skill mapas-de-espana, hazme un mapa de
esta parcela con la foto actual y la zona inundable de 100 años».*

Las respuestas de una IA pueden tener errores: compruébalas en la fuente antes de decidir nada
importante. Ninguna de estas capas sustituye a un certificado oficial.

## Fuentes y créditos

| Organismo | Crédito que muestra el plugin |
| --- | --- |
| Instituto Geográfico Nacional (IGN/CNIG) | © Instituto Geográfico Nacional de España (CC BY 4.0) |
| PNOA | PNOA cedido por © Instituto Geográfico Nacional de España (CC BY 4.0) |
| Sistema Cartográfico Nacional (transportes, hidrografía y códigos postales) | © Sistema Cartográfico Nacional (CC BY 4.0 scne.es) |
| Sentinel-2 | además: contiene datos Copernicus Sentinel modificados |
| Puertos del Estado (zona de agua de los puertos) | © Puertos del Estado (CC BY 4.0) |
| Camino de Santiago | además: etapas: Federación Española de Asociaciones de Amigos del Camino de Santiago (FEAACS) |
| CORINE Land Cover | además: CORINE Land Cover © Unión Europea, Copernicus |
| Ministerio para la Transición Ecológica (MITECO) | © Ministerio para la Transición Ecológica y el Reto Demográfico |
| Dirección General del Catastro | © Dirección General del Catastro |
| Fondo Español de Garantía Agraria (SIGPAC) | © Fondo Español de Garantía Agraria (FEGA) |
| Instituto Geológico y Minero de España | © CN Instituto Geológico y Minero de España (IGME) |

Las condiciones de uso de cada servicio son las de su organismo. El plugin no guarda ni
redistribuye datos: RustGIS pide las imágenes a cada servicio mientras miras el mapa.

## Capas

<!-- capas: generado por scripts/generate.py -->

### Imágenes

| Menú | Capa | Capa del servicio | Servicio |
| --- | --- | --- | --- |
| Botón | PNOA máxima actualidad | `OI.OrthoimageCoverage` | https://www.ign.es/wmts/pnoa-ma |
| PNOA por años | PNOA 2024 | `PNOA2024` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2023 | `PNOA2023` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2022 | `PNOA2022` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2021 | `PNOA2021` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2020 | `PNOA2020` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2019 | `PNOA2019` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2018 | `PNOA2018` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2017 | `PNOA2017` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2016 | `PNOA2016` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2015 | `PNOA2015` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2014 | `PNOA2014` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2013 | `PNOA2013` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2012 | `PNOA2012` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2011 | `PNOA2011` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2010 | `PNOA2010` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2009 | `PNOA2009` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2008 | `PNOA2008` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2007 | `PNOA2007` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2006 | `PNOA2006` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2005 | `PNOA2005` | https://www.ign.es/wms/pnoa-historico |
| PNOA por años | PNOA 2004 | `PNOA2004` | https://www.ign.es/wms/pnoa-historico |
| Vuelos históricos | Vuelo americano (Serie B, 1956-1957) | `AMS_1956-1957` | https://www.ign.es/wms/pnoa-historico |
| Vuelos históricos | Vuelo interministerial (1973-1986) | `Interministerial_1973-1986` | https://www.ign.es/wms/pnoa-historico |
| Vuelos históricos | Vuelo nacional (1981-1986) | `Nacional_1981-1986` | https://www.ign.es/wms/pnoa-historico |
| Vuelos históricos | OLISTAT (1997-1998) | `OLISTAT` | https://www.ign.es/wms/pnoa-historico |
| Vuelos históricos | Vuelo SIGPAC (1997-2003) | `SIGPAC` | https://www.ign.es/wms/pnoa-historico |
| Sentinel-2 | Sentinel-2 verano 2026: falso color natural | `SENTINEL.2026verano_432-1184` | https://wms-satelites-historicos.idee.es/satelites-historicos |
| Sentinel-2 | Sentinel-2 invierno 2026: falso color natural | `SENTINEL.2026invierno_432-1184` | https://wms-satelites-historicos.idee.es/satelites-historicos |
| Sentinel-2 | Sentinel-2 verano 2026: falso color infrarrojo | `SENTINEL.2026verano_843` | https://wms-satelites-historicos.idee.es/satelites-historicos |

### Mapas

| Menú | Capa | Capa del servicio | Servicio |
| --- | --- | --- | --- |
| Botón | Mapa Topográfico Nacional | `MTN` | https://www.ign.es/wmts/mapa-raster |
| IGN Base | IGN Base | `IGNBaseTodo` | https://www.ign.es/wmts/ign-base |
| IGN Base | IGN Base gris | `IGNBase-gris` | https://www.ign.es/wmts/ign-base |
| IGN Base | IGN Base simplificado | `IGNBaseSimplificado` | https://www.ign.es/wmts/ign-base |
| IGN Base | IGN Base para imagen | `IGNBaseOrto` | https://www.ign.es/wmts/ign-base |
| Relieve | Sombreado del relieve | `Relieve` | https://servicios.idee.es/wmts/mdt |
| Relieve | Modelo Digital del Terreno | `EL.ElevationGridCoverage` | https://servicios.idee.es/wmts/mdt |
| Relieve | Curvas de nivel | `EL.ContourLine` | https://servicios.idee.es/wms-inspire/mdt |
| Relieve | Puntos acotados | `EL.SpotElevation` | https://servicios.idee.es/wms-inspire/mdt |
| Relieve | Mapa LiDAR | `EL.GridCoverage` | https://wms-mapa-lidar.idee.es/lidar |
| Cartografía histórica | Primera edición MTN50 | `mtn50-edicion1` | https://www.ign.es/wmts/primera-edicion-mtn |
| Cartografía histórica | Primera edición MTN25 | `mtn25-edicion1` | https://www.ign.es/wmts/primera-edicion-mtn |
| Cartografía histórica | Minutas MTN50 (catastrones) | `catastrones` | https://www.ign.es/wmts/primera-edicion-mtn |
| Cartografía histórica | Planimetrías (minutas cartográficas) | `Minutas` | https://www.ign.es/wms/minutas-cartograficas |

### Territorio

| Menú | Capa | Capa del servicio | Servicio |
| --- | --- | --- | --- |
| Catastro | Catastro: parcelas | `CP.CadastralParcel` | https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx |
| Catastro | Catastro: edificios | `BU.Building` | https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx |
| Catastro | Catastro: direcciones | `AD.Address` | https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx |
| Catastro | Catastro: zonificación | `CP.CadastralZoning` | https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx |
| SIGPAC | Recintos SIGPAC | `AU.Sigpac:recinto` | https://sigpac-hubcloud.es/wms |
| SIGPAC | SIGPAC: cultivo declarado | `AU.Sigpac:cultivo_declarado` | https://sigpac-hubcloud.es/wms |
| Límites y nombres | Unidades administrativas | `AU.AdministrativeUnit` | https://www.ign.es/wms-inspire/unidades-administrativas |
| Límites y nombres | Límites administrativos | `AU.AdministrativeBoundary` | https://www.ign.es/wms-inspire/unidades-administrativas |
| Límites y nombres | Nombres geográficos (NGBE) | `GN.GeographicalNames` | https://www.ign.es/wms-inspire/ngbe |
| Límites y nombres | Códigos postales | `codigo-postal` | https://www.cartociudad.es/wms-inspire/direcciones-ccpp |
| Transportes | Red viaria | `TN.RoadTransportNetwork.RoadLink` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Red ferroviaria | `TN.RailTransportNetwork.RailwayLink` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Estaciones de tren y metro | `TN.RailTransportNetwork.RailwayStationArea` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Aeropuertos y aeródromos | `TN.AirTransportNetwork.AerodromeArea` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Pistas de aterrizaje | `TN.AirTransportNetwork.RunwayArea` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Puertos | `TN.WaterTransportNetwork.PortArea` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Puertos del Estado: zona de agua | `TN.WaterTransportNetwork.FairwayArea` | https://geoserver.puertos.es/wms-inspire/puertos |
| Transportes | Áreas de servicio de carretera | `TN.RoadTransportNetwork.RoadServiceArea` | https://servicios.idee.es/wms-inspire/transportes |
| Transportes | Teleféricos y telesillas | `TN.CableTransportNetwork.CablewayLink` | https://servicios.idee.es/wms-inspire/transportes |
| Camino de Santiago | Camino de Santiago: Camino Francés | `camino_frances` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos del Norte | `caminos_norte` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos de Galicia | `caminos_galicia` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos Portugueses | `caminos_portugueses` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos del Centro | `caminos_centro` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos Andaluces | `caminos_andaluces` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos del Sureste | `caminos_sureste` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos del Este | `caminos_este` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos del Nordeste | `caminos_nordeste` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos Insulares | `caminos_insulares` | https://www.ign.es/wms-inspire/camino-santiago |
| Camino de Santiago | Camino de Santiago: Caminos en Francia | `caminos_francia` | https://www.ign.es/wms-inspire/camino-santiago |
| Cuadrículas y geodesia | Hojas del MTN25 | `cuadricula-mtn25-actual` | https://www.ign.es/wms-inspire/cuadriculas |
| Cuadrículas y geodesia | Hojas del MTN50 | `cuadricula-mtn50-actual` | https://www.ign.es/wms-inspire/cuadriculas |
| Cuadrículas y geodesia | Red ERGNSS | `RED_ERGNSS` | https://www.ign.es/wms-inspire/redes-geodesicas |
| Cuadrículas y geodesia | Red REGENTE | `RED_REGENTE` | https://www.ign.es/wms-inspire/redes-geodesicas |
| Cuadrículas y geodesia | Red de Orden Inferior (ROI) | `RED_ROI` | https://www.ign.es/wms-inspire/redes-geodesicas |
| Cuadrículas y geodesia | Red de nivelación (REDNAP) | `RED_NAP` | https://www.ign.es/wms-inspire/redes-geodesicas |

### Medio ambiente

| Menú | Capa | Capa del servicio | Servicio |
| --- | --- | --- | --- |
| Ocupación del suelo | Cubierta terrestre | `LC.LandCoverSurfaces` | https://servicios.idee.es/wms-inspire/ocupacion-suelo |
| Ocupación del suelo | Usos del suelo | `LU.ExistingLandUse` | https://servicios.idee.es/wms-inspire/ocupacion-suelo |
| Ocupación del suelo | CORINE Land Cover 2018 | `corine2018` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | CORINE Land Cover 2012 | `corine2012` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | CORINE Land Cover 2006 | `corine2006` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | CORINE Land Cover 2000 | `corine2000` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | CORINE Land Cover 1990 | `corine1990` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | SIOSE 2014 | `siose2014` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | SIOSE 2011 | `siose2011` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | SIOSE 2009 | `siose2009` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Ocupación del suelo | SIOSE 2005 | `siose2005` | https://servicios.idee.es/wms-inspire/ocupacion-suelo-historico |
| Mapa Forestal | Mapa Forestal: formaciones arboladas | `ff_form_arbolada` | https://iepnb.gob.es/geoserver/foto_fija_mfe/wms |
| Mapa Forestal | Mapa Forestal: tipo de bosque | `ff_tipo_bosque` | https://iepnb.gob.es/geoserver/foto_fija_mfe/wms |
| Mapa Forestal | Mapa Forestal: usos | `ff_uso` | https://iepnb.gob.es/geoserver/foto_fija_mfe/wms |
| Mapa Forestal | Propiedad de los montes (2025) | `propiedad_montes_2025` | https://iepnb.gob.es/geoserver/propiedad_montes/wms |
| Espacios protegidos | Red Natura 2000 | `rn2000` | https://iepnb.gob.es/geoserver/RN2000/rn2000/wms |
| Espacios protegidos | Espacios Naturales Protegidos | `enp` | https://iepnb.gob.es/geoserver/ENP/enp/wms |
| Espacios protegidos | Humedales Ramsar | `RAMSAR` | https://iepnb.gob.es/geoserver/convenio_internacional/RAMSAR/wms |
| Espacios protegidos | Reservas de la Biosfera | `MAB` | https://iepnb.gob.es/geoserver/convenio_internacional/MAB/wms |
| Agua | Red hidrográfica | `HY.Network` | https://servicios.idee.es/wms-inspire/hidrografia |
| Agua | Masas de agua | `HY.PhysicalWaters.Waterbodies` | https://servicios.idee.es/wms-inspire/hidrografia |
| Agua | Humedales | `HY.PhysicalWaters.Wetland` | https://servicios.idee.es/wms-inspire/hidrografia |
| Agua | Cuencas hidrográficas | `HY.PhysicalWaters.Catchments` | https://servicios.idee.es/wms-inspire/hidrografia |
| Agua | Masas de agua subterránea (2022-2027) | `masas_aguasub_2027` | https://gis.miteco.gob.es/geoserver/agua/masas_aguasub_2027/wms |
| Geología | Mapa geológico 1:1.000.000 | `0` | https://mapas.igme.es/gis/services/Cartografia_Geologica/IGME_Geologico_1M/MapServer/WMSServer |
| Geología | MAGNA 50: litologías | `0` | https://mapas.igme.es/gis/services/Cartografia_Geologica/IGME_MAGNA_50/MapServer/WMSServer |
| Geología | GEODE: unidades geológicas | `1` | https://mapas.igme.es/gis/services/Cartografia_Geologica/IGME_Geode_50/MapServer/WMSServer |
| Geología | Mapa de permeabilidad 1:200.000 | `0` | https://mapas.igme.es/gis/services/Cartografia_Tematica/IGME_Permeabilidad_200/MapServer/WMSServer |
| Dominio público | Vías pecuarias (2024) | `rgvp_2024` | https://iepnb.gob.es/geoserver/vias_pecuarias/rgvp_2024/wms |
| Dominio público | Dominio público marítimo-terrestre | `dominio_publico_maritimo_terrestre` | https://gis.miteco.gob.es/geoserver/costas/dominio_publico_maritimo_terrestre/wms |

### Riesgos naturales

| Menú | Capa | Capa del servicio | Servicio |
| --- | --- | --- | --- |
| Inundaciones | Zonas inundables T=100 años | `Zi_laminas_q100` | https://gis.miteco.gob.es/geoserver/agua/Zi_laminas_q100/wms |
| Inundaciones | Zonas inundables T=500 años | `Zi_laminas_q500` | https://gis.miteco.gob.es/geoserver/agua/Zi_laminas_q500/wms |
| Inundaciones | Zona de flujo preferente | `ZI_Laminas_ZFP` | https://gis.miteco.gob.es/geoserver/agua/ZI_Laminas_ZFP/wms |
| Inundaciones | Inundación fluvial T=10 años | `NZ.Flood.FluvialT10` | https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones |
| Inundaciones | Inundación fluvial T=100 años | `NZ.Flood.FluvialT100` | https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones |
| Inundaciones | Inundación fluvial T=500 años | `NZ.Flood.FluvialT500` | https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones |
| Inundaciones | Inundación marina T=100 años | `NZ.Flood.MarinaT100` | https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones |
| Inundaciones | Inundación marina T=500 años | `NZ.Flood.MarinaT500` | https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones |
| Terremotos | Terremotos últimos 365 días | `Ultimos365dias` | https://www.ign.es/wms-inspire/geofisica |
| Terremotos | Catálogo de terremotos | `NZ.ObservedEvent` | https://www.ign.es/wms-inspire/geofisica |
| Terremotos | Peligrosidad sísmica 2015 (PGA 475) | `HazardArea2015.PGA475_p` | https://www.ign.es/wms-inspire/geofisica |
| Terremotos | Fallas activas en el Cuaternario (QAFI) | `3` | https://mapas.igme.es/gis/services/BasesDatos/IGME_QAFI/MapServer/WMSServer |
| Botón | Frecuencia de incendios forestales 2006-2015 | `frec_incend_2006_2015` | https://iepnb.gob.es/geoserver/incendios_forestales/frec_incend_2006_2015/wms |

<!-- /capas -->

## Desarrollo

Necesitas Rust estable con el destino WebAssembly, Python 3.11 o posterior y, para las pruebas,
[`rustgis-cli`](https://github.com/opengeos/RustGIS/releases).

```bash
rustup target add wasm32-unknown-unknown
```

La tabla de servicios, capas, textos y la pestaña está en `scripts/generate.py`, que escribe
`plugin.json`, `src/catalog.rs`, `scripts/layers.json` y la lista de capas de este README. No
edites esos archivos a mano.

```bash
python3 scripts/generate.py                  # tras cambiar el catálogo
cargo test                                   # pruebas del plugin
python3 scripts/package.py                   # compila, pasa las comprobaciones del registro y empaqueta en dist/
python3 scripts/smoke.py                     # ejecuta cada comando en rustgis-cli
uv run --with pillow scripts/check_layers.py # añade y dibuja cada capa; hoja de contactos en target/check/
```

Si añades o quitas una capa, actualiza también `skills/mapas-de-espana/SKILL.md`: `cargo test` falla
si la skill nombra una capa que no existe o se deja alguna.

`check_layers.py` sirve para saber si un organismo ha movido o cambiado un servicio: dibuja cada
capa sobre un mapa en blanco en un sitio donde tiene datos y avisa de las que salen vacías.

Para publicar una versión, cambia `version` en `scripts/generate.py` y en `Cargo.toml`, regenera y
sube la etiqueta `vX.Y.Z`: el flujo *Release* compila y prueba el plugin en GitHub y publica la
versión con el `.rgplugin` y su ficha del registro, `capas-espana.json`, para enviarla a
[opengeos/rustgis-plugins](https://github.com/opengeos/rustgis-plugins).

`.cargo/config.toml` deja que `cargo test` enlace en macOS: el plugin importa funciones que solo da
RustGIS, y el enlazador de macOS rechaza por defecto los símbolos sin resolver.

## Licencia

MIT. `scripts/package.py`, `scripts/smoke.py` y `.github/workflows/release.yml` vienen de
[rustgis-plugin-template](https://github.com/opengeos/rustgis-plugin-template) (MIT). Ver
[LICENSE](LICENSE).

---

## English

**Capas de España** is a RustGIS plugin that adds a **Spain** ribbon tab with Spain's main public
WMS and WMTS layers: current and historical PNOA orthophotos, the National Topographic Map, relief,
land cover (SIOSE, CORINE), the Forest Map, Natura 2000, flood zones, transport, the Camino de
Santiago, the cadastre, SIGPAC, postal codes, Sentinel-2 imagery, geology,
earthquakes and more. Each layer is added as a full service layer (legend, Identify, scale range) under its official Spanish
name. The plugin's interface is in English and Spanish.

Download the `.rgplugin` from
[Releases](https://github.com/robermaps/rustgis-capas-espana/releases) and install it with
*Plugins › Plugin Manager › Settings › Install From File…* or `rustgis-cli plugins install`; it
works in the desktop app, the web app and `rustgis-cli`. RustGIS
gives such layers no credit line, so the plugin names each layer's source in the status bar: cite
it when you publish a map. Layers that are only drawn close in are added without moving the map,
with a note of the scale to zoom to.

**AI agents.** The plugin carries a [skill](skills/mapas-de-espana/SKILL.md), `mapas-de-espana`, that
tells an agent which layer to use, in what order and at what scale, and which source to cite. RustGIS's
own assistant reads it when needed; over MCP it is the prompt `capas-espana:mapas-de-espana`, and the
agent needs `rustgis-cli mcp --access full` to run plugin commands.

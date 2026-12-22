---
name: mapas-de-espana
description: Official public map layers of Spain, one command each - PNOA aerial photos (today and 1956 to 2024), topographic maps, relief, land cover, forest, protected areas, rivers, groundwater, flood zones and depths, forest fires, roads, railways, airports and ports, drovers' roads, Camino de Santiago, cadastre (Catastro), farm parcels (SIGPAC), postal codes, geology and earthquakes. Use for any map of, or question about, a place in Spain.
---

# Maps of Spain

Command search doesn't list these commands: run them by the ids below, as `plugin:capas-espana/<id>`
with `{}` or `{"name": "..."}`. They need plugin and network access; if a run is refused for access,
tell the user how to allow it instead of looking for other servers.

## Steps

1. Add the background first and the thematic layers after it: each new layer goes on top.
2. Then go to the place: `map.goToXY` `{"lon", "lat", "scale"}`, closer than the layer's limit below. In this
   order, because the first layer added to an empty map can move the view to the whole country, without warning.
3. Look with `view_map`, and check the scale it reports. An opaque layer hides those under it:
   `map.setTiles` `{"name", "opacity": 0.6}`, or `"visible": false` once you have asked it what you needed.
   Check too that the photo matches the place the user described (a beachfront, a town, a field).
4. Give the user the source that each command's notice names.

## Layers (the scale is the farthest at which it draws)

- Background: `pnoa` (photo, now), `mtn` (topographic), `ign-base`, `ign-base-gris` (under data), `ign-base-simplificado`, `ign-base-orto` (names over a photo), `relieve`, `lidar`, `mdt`, `curvas-nivel` (1:130,000), `puntos-acotados` (1:34,000)
- Past photos: `pnoa-2004` to `pnoa-2024` (only the areas flown that year), `vuelo-americano` (1956-57, all Spain), `vuelo-interministerial` (1973-86), `vuelo-nacional` (1981-86), `vuelo-olistat` (1997-98), `vuelo-sigpac` (1997-2003)
- Satellite, whole country in one season: `sentinel2-verano`, `sentinel2-invierno` (near-natural colours, 2026), `sentinel2-verano-infrarrojo` (growing plants in red)
- Old maps: `mtn50-primera-edicion`, `mtn25-primera-edicion`, `catastrones`, `planimetrias`
- Boundaries and names: `unidades-administrativas`, `limites-administrativos`, `nombres-geograficos`, `codigos-postales` (1:290,000)
- Transport: `red-viaria` (roads, streets, tracks), `red-ferroviaria` (train, metro, tram), `estaciones-ferroviarias`, `aeropuertos`, `pistas-aterrizaje`, `puertos`, `puertos-zona-agua` (the State's ports only), `areas-servicio`, `telefericos` (all small shapes: zoom in to see them)
- Camino de Santiago: `camino-frances` (from Roncesvalles and Somport), `caminos-norte` (Norte, Primitivo, Salvador, Lebaniego, Vasco, Baztán), `caminos-galicia` (Inglés, Fisterra, Invierno, Portugués from Tui), `caminos-portugueses` (in Portugal), `caminos-centro` (Madrid, Soria, Toledo, Zamora to Astorga), `caminos-andaluces` (Vía de la Plata, Mozárabe, Vía Augusta), `caminos-sureste` (Sureste, Lana, Alba, Almería, Murcia), `caminos-este` (Levante, Sagunto, Requena), `caminos-nordeste` (Ebro, Catalonia, Castellón), `caminos-insulares` (Gran Canaria), `caminos-francia`
- Land cover: `cubierta-terrestre` and `usos-suelo` (best source for each scale), `corine-1990|2000|2006|2012|2018` (1:270,000), `siose-2005|2009|2011|2014` (1:140,000)
- Forest: `mfe-formaciones-arboladas`, `mfe-tipo-bosque`, `mfe-usos`, `montes-propiedad` (who owns the forest)
- Nature and water: `red-natura-2000`, `espacios-naturales-protegidos`, `humedales-ramsar`, `reservas-biosfera`, `red-hidrografica`, `masas-agua`, `humedales`, `cuencas` (sub-basins show closer in), `aguas-subterraneas`
- Public domain: `vias-pecuarias` (drovers' roads; no data in Galicia, Asturias, the Balearic or the Canary Islands, little in Catalonia: say so), `dominio-maritimo-terrestre` (coast: DPMT is the public domain, RM the seashore, SP the protection easement; approved or provisional)
- Flood zones, by return period in years: `zonas-inundables-100`, `zonas-inundables-500`, `zona-flujo-preferente`. With the water's depth: `inundacion-fluvial-10`, `inundacion-fluvial-100`, `inundacion-fluvial-500` (rivers), `inundacion-marina-100`, `inundacion-marina-500` (the sea)
- Cadastre: `catastro-parcelas`, `catastro-edificios`, `catastro-zonificacion` (1:18,000), `catastro-direcciones` (1:36,000). Empty in Navarre and the Basque Country, which keep their own cadastres: say so
- Farming: `sigpac-recintos`, `sigpac-cultivo-declarado` (1:9,000)
- Geology: `mapa-geologico-1m` (overview), `magna-50`, `geode-50` (1:290,000), `permeabilidad-200` (1:290,000)
- Earthquakes: `terremotos-ultimo-ano`, `terremotos-catalogo` (since 1370; slow for the whole country), `peligrosidad-sismica` (peak ground acceleration in g, 475-year return period), `fallas-cuaternario` (faults active in the last 2.6 million years)
- Forest fires: `incendios-forestales` (number per municipality, 2006-2015, small outbreaks included)
- Map sheets and geodesy: `hojas-mtn25`, `hojas-mtn50`, `red-ergnss`, `red-regente`, `red-roi`, `red-rednap`

## Questions about a point

Zoom in to 1:1,000 or closer first: RustGIS asks about the map's pixel, and zoomed out the answer can be
about another place, without warning. Then run `identify.featureInfo` `{"layer": "<layer name>", "lon", "lat"}`.

- Areas answer anywhere inside them: flood zones, Natura 2000, protected areas, administrative units, geology,
  wetlands, basins, groundwater, seismic hazard, postal codes, forest ownership, permeability,
  fires per municipality, map sheets, stations, airports, ports, and `catastro-parcelas` ("not found" usually means a street).
- `catastro-edificios` answers only on a building's footprint. Off it, it says "Sistema no disponible", which
  is not an outage: draw the buildings, look for the one you want and ask on it.
- Flood depth comes in metres, as `GRAY_INDEX`. 3.4E38, 0 or any negative value means no depth mapped there: say that, never
  give it as a depth. Near the coast ask about the rivers' flood zones and the sea's: they are separate layers.
- Lines and points (roads, railways, the Camino, drovers' roads, the coastal domain, faults, earthquakes, geodesy) answer only on the drawn line or symbol.
- Land cover, forest and SIGPAC may not answer: read the map and its legend, and say so.
- An empty answer is not proof that nothing is there. Services time out at times: try again once.

## Figures (areas, counts, intersections)

These layers are pictures: never estimate figures by eye. The services of the 100- and 500-year river flood
zones, `zona-flujo-preferente`, Natura 2000, protected areas and forest also offer their polygons: take the
layer's address from `list_layers`, up to `/ows`, and list them with `service.layers` `{"url", "type": "wfs"}`.
Add only the area you need, then use the geoprocessing tools. For other layers, say that the figure needs data
from elsewhere. Say which source and method gave a figure, and that it is approximate.

## Limits

Flood layers cover only the studied rivers and coasts, so no colour doesn't mean no risk. The Camino's stages
are an aid for walkers, not a definitive route. No layer here replaces an official certificate.

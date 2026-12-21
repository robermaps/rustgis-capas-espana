//! Capas de España: a ribbon tab of Spain's main public WMS and WMTS layers.
//!
//! Each layer is a command that asks RustGIS's own `service.add` for it, so the layer comes with
//! what its service gives: the legend, Identify (GetFeatureInfo) and the scales it is drawn at.
//! `service.add` reads the service's capabilities; on the desktop it does so off the frame,
//! answering `{"pending": true}`, and RustGIS runs the command again once they are read. In the
//! web app it refuses to read them, so the command fetches them itself (`host.fetch`, which there
//! answers `{"pending": true}` the same way) and hands them to `service.add` as `text`.
//!
//! `service.add` can't give a layer a credit line, so the command says where the data is from
//! when it adds it. Some services draw only from close in: the command says so when the view is
//! farther out, and leaves the view where it is.
//!
//! The catalog (`catalog.rs`) and `plugin.json` are generated from one table by
//! `scripts/generate.py`.

use rustgis_plugin::{Request, Value, host, json};

mod catalog;

pub use catalog::{LAYERS, SERVICES};

/// `plugin.json`, for its translations.
const MANIFEST: &str = include_str!("../plugin.json");

/// A web map service of the catalog.
#[derive(Clone, Copy, Debug)]
pub struct Service {
    pub key: &'static str,
    /// `wms` or `wmts`, as `service.add` takes it.
    pub kind: &'static str,
    /// Its capabilities address, without the query.
    pub url: &'static str,
    /// The start of the GetMap or GetTile address it advertises: its layers on the map begin so.
    pub prefix: &'static str,
    /// Who the data is from.
    pub credit: &'static str,
}

/// A layer of the catalog, and the command that adds it.
#[derive(Clone, Copy, Debug)]
pub struct Layer {
    /// The command id.
    pub id: &'static str,
    /// Its service, an index into [`SERVICES`].
    pub service: usize,
    /// The layer's name in its service.
    pub name: &'static str,
    /// Its name in the Layers pane.
    pub title: &'static str,
    /// The zoom its service starts drawing it at, when the capabilities don't say so (0: none).
    pub min_zoom: u8,
}

fn handle(req: Request) -> Result<Value, String> {
    if let Some(layer) = LAYERS.iter().find(|l| l.id == req.id) {
        return add(&req, layer);
    }
    match req.id.as_str() {
        "clear" => clear(&req),
        other => Err(format!("Capas de España has no command '{other}'")),
    }
}

rustgis_plugin::export!(handle);

fn add(req: &Request, layer: &Layer) -> Result<Value, String> {
    let service = &SERVICES[layer.service];
    let title = req.str("name").map(str::trim).filter(|n| !n.is_empty()).unwrap_or(layer.title);
    let Some(added) = add_from_service(service, layer, title)
        .map_err(|e| req.tr(MANIFEST, "Couldn't add {name}: {error}", &[("name", title), ("error", &e)]))?
    else {
        // Runs again once the capabilities are read, when the same calls add the layer.
        return Ok(json!({}));
    };
    let mut text = req.tr(MANIFEST, "{name} added. Source: {credit}.", &[("name", title), ("credit", service.credit)]);
    let index = added["index"].as_u64();
    if let Some(scale) =
        index.map(|i| starting_zoom(i, layer.min_zoom)).transpose()?.flatten().and_then(scale_to_see).filter(|s| *s < WHOLE_COUNTRY)
    {
        text.push(' ');
        text.push_str(&req.tr(MANIFEST, "It shows from about 1:{scale}: zoom in to see it.", &[("scale", &digits(scale, &req.lang))]));
    }
    if matches!(layer.id, "catastro-parcelas" | "catastro-edificios") {
        // RustGIS asks about the point's pixel: at 1:2,500 it can already fall in the next building.
        text.push(' ');
        text.push_str(&req.tr(
            MANIFEST,
            "Zoom in to 1:1,000 or closer before you identify a parcel or a building: from farther out, the reference may be the next one's.",
            &[],
        ));
    }
    host::notify(&text);
    Ok(added)
}

/// A scale all of Spain fits in: a layer drawn from farther out needs no note.
const WHOLE_COUNTRY: f64 = 5_000_000.0;

/// What `service.add` answers in the web app, where it reads no capabilities itself.
const WEB_APP_REFUSAL: &str = "in the web app";

/// Adds `layer` through `service.add`: its answer, or None while the capabilities are still being
/// read (the command then runs again).
fn add_from_service(service: &Service, layer: &Layer, title: &str) -> Result<Option<Value>, String> {
    let mut params = json!({"url": service.url, "type": service.kind, "layer": layer.name, "name": title});
    let added = match host::run("service.add", params.clone()) {
        Err(e) if e.contains(WEB_APP_REFUSAL) => {
            let fetched = host::call("host.fetch", json!({"url": capabilities_url(service), "json": false}))?;
            if fetched.get("pending").is_some() {
                return Ok(None);
            }
            params["text"] = fetched["text"].clone();
            host::run("service.add", params)?
        }
        other => other?,
    };
    Ok(added.get("pending").is_none().then_some(added))
}

/// The address `service.add` reads a service's capabilities at.
fn capabilities_url(service: &Service) -> String {
    format!("{}?SERVICE={}&REQUEST=GetCapabilities", service.url, service.kind.to_ascii_uppercase())
}

/// The map's tile layers, top first: `[{"index", "name", "url", "minZoom", …}]`.
fn tile_layers() -> Result<Vec<Value>, String> {
    host::run("map.tiles", json!({}))?.as_array().cloned().ok_or_else(|| "map.tiles returned an unexpected result".to_string())
}

/// The zoom the tile layer at `index` starts at: its service's (from the capabilities' scales),
/// raised to `hint` when the service draws nothing farther out without saying so. None when it
/// is drawn at every zoom.
fn starting_zoom(index: u64, hint: u8) -> Result<Option<u8>, String> {
    let own = tile_layers()?
        .iter()
        .find(|t| t["index"].as_u64() == Some(index))
        .and_then(|t| t["minZoom"].as_u64())
        .and_then(|z| u8::try_from(z).ok())
        .unwrap_or(0);
    if hint > own {
        // Not asked for where the service would answer an empty picture.
        host::run("map.setTiles", json!({"index": index, "minZoom": hint}))?;
    }
    Ok(Some(own.max(hint)).filter(|z| *z > 0))
}

/// The scale the map must reach for a tile layer starting at `min_zoom` to be drawn, or None when
/// the view is already there (or can't be read).
fn scale_to_see(min_zoom: u8) -> Option<f64> {
    let link = host::run("map.link", json!({})).ok()?;
    let zoom = link_zoom(link["hash"].as_str()?)?;
    let scale = host::view().ok()?["scale"].as_f64()?;
    needed_scale(zoom, scale, min_zoom)
}

/// The view's zoom in a map link (`#zoom/lat/lon`, MapLibre's: a 512-pixel world at zoom 0).
fn link_zoom(hash: &str) -> Option<f64> {
    hash.trim_start_matches('#').split('/').next()?.parse().ok().filter(|z: &f64| z.is_finite())
}

/// RustGIS asks a tile layer for 256-pixel tiles at the level `floor(link zoom + 1.4)` (a level
/// above the link's, taken a little before halfway), and draws nothing below its `minZoom`. So
/// `min_zoom` is reached at link zoom `min_zoom - 1.4`, at the scale `scale` times 2 to the power
/// of the levels still to go in. None when the view is there already.
fn needed_scale(zoom: f64, scale: f64, min_zoom: u8) -> Option<f64> {
    let threshold = f64::from(min_zoom) - 1.4;
    (zoom < threshold && scale.is_finite() && scale > 0.0).then(|| round_scale(scale * (zoom - threshold).exp2()))
}

/// A scale denominator rounded down to two significant figures: 1:13,000, 1:350,000.
fn round_scale(scale: f64) -> f64 {
    let unit = 10f64.powf((scale.log10().floor() - 1.0).max(0.0));
    (scale / unit).floor() * unit
}

/// `n` with its thousands grouped as the interface language writes them.
fn digits(n: f64, lang: &str) -> String {
    let separator =
        if lang.starts_with("en") || lang.starts_with("zh") || lang.starts_with("ja") || lang.starts_with("ko") { ',' } else { '.' };
    let plain = format!("{:.0}", n.max(0.0));
    let mut out = String::new();
    for (i, c) in plain.chars().enumerate() {
        if i > 0 && (plain.len() - i) % 3 == 0 {
            out.push(separator);
        }
        out.push(c);
    }
    out
}

/// Whether a tile layer's address is one of the catalog's services.
fn is_ours(url: &str) -> bool {
    let url = url.to_ascii_lowercase();
    SERVICES.iter().any(|s| url.starts_with(&s.prefix.to_ascii_lowercase()))
}

/// Removes the tile layers of the catalog's services, bottom first so the indexes stay valid.
fn clear(req: &Request) -> Result<Value, String> {
    let mut removed = Vec::new();
    for t in tile_layers()?.iter().rev() {
        if t["url"].as_str().is_some_and(is_ours) {
            host::run("map.removeTiles", json!({"index": t["index"]}))?;
            removed.push(t["name"].clone());
        }
    }
    host::notify(&match removed.len() {
        0 => req.tr(MANIFEST, "There are no Capas de España layers on the map.", &[]),
        1 => req.tr(MANIFEST, "Removed one layer of Capas de España.", &[]),
        n => req.tr(MANIFEST, "Removed {n} layers of Capas de España.", &[("n", &n.to_string())]),
    });
    Ok(json!({"removed": removed}))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_catalog_holds_together() {
        let manifest: Value = serde_json::from_str(MANIFEST).unwrap();
        let commands: Vec<&str> = manifest["commands"].as_array().unwrap().iter().map(|c| c["id"].as_str().unwrap()).collect();
        for l in LAYERS {
            assert!(l.service < SERVICES.len(), "{}", l.id);
            assert!(commands.contains(&l.id), "{} has no command", l.id);
            assert!(!l.title.contains('\n'), "{}", l.id);
        }
        assert_eq!(commands.len(), LAYERS.len() + 1);
        for s in SERVICES {
            assert!(s.prefix.starts_with("https://") && s.url.starts_with("https://") && !s.url.contains('?'), "{}", s.key);
        }
    }

    #[test]
    fn the_skill_names_the_layers_there_are() {
        let skill = include_str!("../skills/mapas-de-espana/SKILL.md");
        let list = skill.split("\n## Layers").nth(1).unwrap().split("\n## ").next().unwrap();
        let mut named = Vec::new();
        for code in list.split('`').skip(1).step_by(2) {
            // `corine-1990|2000` stands for corine-1990 and corine-2000.
            let mut parts = code.split('|');
            let first = parts.next().unwrap();
            let stem = first.rfind('-').map_or("", |i| &first[..=i]);
            named.push(first.to_string());
            named.extend(parts.map(|p| format!("{stem}{p}")));
        }
        for id in &named {
            assert!(id == "clear" || LAYERS.iter().any(|l| l.id == id), "the skill names {id}, which isn't a layer");
        }
        for l in LAYERS {
            // The PNOA's years are given as a range.
            assert!(l.id.starts_with("pnoa-20") || named.iter().any(|id| id == l.id), "the skill doesn't name {}", l.id);
        }
    }

    #[test]
    fn every_message_has_its_spanish() {
        let manifest: Value = serde_json::from_str(MANIFEST).unwrap();
        let source = include_str!("lib.rs");
        let es = manifest["i18n"]["es"].as_object().unwrap();
        let mut found = 0;
        for piece in source.split("req.tr(MANIFEST, \"").skip(1) {
            let message = &piece[..piece.find('"').unwrap()];
            if message.is_empty() {
                continue;
            }
            found += 1;
            assert!(es.contains_key(message), "no Spanish for {message:?}");
        }
        assert!(found >= 5);
    }

    fn request(lang: &str) -> Request {
        Request {
            kind: rustgis_plugin::Kind::Command,
            id: "pnoa".into(),
            params: json!({}),
            layers: Default::default(),
            files: Default::default(),
            lang: lang.into(),
            panel: Default::default(),
            panel_changed: Vec::new(),
        }
    }

    #[test]
    fn messages_follow_the_interface_language() {
        let args = [("name", "PNOA"), ("credit", "IGN")];
        assert_eq!(request("es").tr(MANIFEST, "{name} added. Source: {credit}.", &args), "Añadida: PNOA. Fuente: IGN.");
        assert_eq!(request("en").tr(MANIFEST, "{name} added. Source: {credit}.", &args), "PNOA added. Source: IGN.");
        // A language without a table stays in English.
        assert_eq!(request("de").tr(MANIFEST, "{name} added. Source: {credit}.", &args), "PNOA added. Source: IGN.");
        let scale = [("scale", "350.000")];
        assert_eq!(
            request("es").tr(MANIFEST, "It shows from about 1:{scale}: zoom in to see it.", &scale),
            "Se ve desde 1:350.000 aprox.: acerca el mapa para verla."
        );
    }

    #[test]
    fn capabilities_are_asked_as_service_add_asks_them() {
        let wmts = SERVICES.iter().find(|s| s.key == "pnoa-ma").unwrap();
        assert_eq!(capabilities_url(wmts), "https://www.ign.es/wmts/pnoa-ma?SERVICE=WMTS&REQUEST=GetCapabilities");
        let wms = SERVICES.iter().find(|s| s.key == "catastro").unwrap();
        assert_eq!(
            capabilities_url(wms),
            "https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx?SERVICE=WMS&REQUEST=GetCapabilities"
        );
    }

    #[test]
    fn link_zoom_reads_the_hash() {
        assert_eq!(link_zoom("#11.49/40.44003/-3.71"), Some(11.49));
        assert_eq!(link_zoom("9/40/-3/20/45"), Some(9.0));
        assert_eq!(link_zoom("#/40/-3"), None);
    }

    #[test]
    fn the_scale_to_see_a_layer() {
        // CORINE (minZoom 11) shows from link zoom 9.6; the view is already there at 9.7.
        assert_eq!(needed_scale(9.7, 500_000.0, 11), None);
        // Two levels out: four times closer.
        let s = needed_scale(7.6, 2_000_000.0, 11).unwrap();
        assert_eq!(s, 500_000.0);
        assert_eq!(needed_scale(10.0, 0.0, 16), None);
    }

    #[test]
    fn scales_round_to_two_figures() {
        assert_eq!(round_scale(13_456.0), 13_000.0);
        assert_eq!(round_scale(354_999.0), 350_000.0);
        assert_eq!(round_scale(87.0), 87.0);
        assert_eq!(digits(350_000.0, "es"), "350.000");
        assert_eq!(digits(13_000.0, "en"), "13,000");
        assert_eq!(digits(500.0, "es"), "500");
        assert_eq!(digits(1_234_567.0, "es"), "1.234.567");
    }

    #[test]
    fn layers_are_recognised_by_their_address() {
        assert!(is_ours("https://www.ign.es/wmts/pnoa-ma?SERVICE=WMTS&REQUEST=GetTile&TILEMATRIX={z}"));
        assert!(is_ours("https://iepnb.gob.es/geoserver/RN2000/rn2000/ows?SERVICE=WMS&REQUEST=GetMap"));
        assert!(is_ours("https://sigpac-hubcloud.es/wms/ows?SERVICE=WMS"));
        assert!(!is_ours("https://tile.openstreetmap.org/{z}/{x}/{y}.png"));
        assert!(!is_ours("https://www.ign.es/wmts/otro-servicio?SERVICE=WMTS"));
    }
}

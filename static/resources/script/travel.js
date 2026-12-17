// Travel map: visited countries are inferred from the places' coordinates
// (point-in-polygon against Natural Earth 1:50m country shapes), places are drawn as dots.
(function () {
  "use strict";
  var WORLD_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json";
  var NEAREST_MAX_DEG = 0.5; // coastal/island places just outside a simplified shape
  var places = window.TRAVEL_PLACES || [];
  var STYLE = {
    work:     { stroke: "#b3001b", fill: "#e10600", dot: "#7a0012" },
    lived:    { stroke: "#1a4f9c", fill: "#2f74d0", dot: "#123a73" },
    personal: { stroke: "#b08a00", fill: "#f5c400", dot: "#8a6d00" },
  };
  // Country colour priority, and dot drawing order (later = on top)
  var RANK = { personal: 0, lived: 1, work: 2 };
  var DRAW = { personal: 0, work: 1, lived: 2 };
  function typeOf(p) { return STYLE[p.type] ? p.type : "personal"; }

  // --- geometry helpers (GeoJSON coordinates are [lon, lat]) ---
  function inRing(lon, lat, ring) {
    var inside = false;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      var xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
      if ((yi > lat) !== (yj > lat) && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }
  function polygons(geom) {
    if (!geom) return [];
    return geom.type === "Polygon" ? [geom.coordinates] : geom.type === "MultiPolygon" ? geom.coordinates : [];
  }
  function contains(feature, lon, lat) {
    return polygons(feature.geometry).some(function (poly) {
      if (!inRing(lon, lat, poly[0])) return false;
      for (var h = 1; h < poly.length; h++) if (inRing(lon, lat, poly[h])) return false; // hole
      return true;
    });
  }
  function nearestVertexDist(feature, lon, lat) {
    var best = Infinity;
    polygons(feature.geometry).forEach(function (poly) {
      poly[0].forEach(function (p) {
        var d = Math.hypot(p[0] - lon, p[1] - lat);
        if (d < best) best = d;
      });
    });
    return best;
  }
  function countryOf(features, place) {
    for (var i = 0; i < features.length; i++) if (contains(features[i], place.lon, place.lat)) return features[i];
    var best = null, bestD = NEAREST_MAX_DEG;
    features.forEach(function (f) {
      var d = nearestVertexDist(f, place.lon, place.lat);
      if (d < bestD) { bestD = d; best = f; }
    });
    return best;
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  function init() {
    var el = document.getElementById("travel-map");
    if (!el || !window.L || !window.topojson) return;
    var map = L.map(el, { worldCopyJump: true, minZoom: 1 }).setView([30, 0], 2);
    L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}", {
      attribution: "Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ; borders: Natural Earth",
      maxNativeZoom: 16,
      maxZoom: 18,
    }).addTo(map);

    fetch(WORLD_URL)
      .then(function (r) { return r.json(); })
      .then(function (world) {
        var features = topojson.feature(world, world.objects.countries).features;
        var byCountry = {}; // name -> {feature, places}
        var unknown = [];
        places.forEach(function (p) {
          var f = countryOf(features, p);
          if (!f) { unknown.push(p); return; }
          var name = f.properties.name;
          (byCountry[name] = byCountry[name] || { feature: f, places: [] }).places.push(p);
        });
        var names = Object.keys(byCountry).sort();

        // A country takes the highest type of its places: work > lived > personal
        function countryType(name) {
          return byCountry[name].places.reduce(function (best, p) {
            return RANK[typeOf(p)] > RANK[best] ? typeOf(p) : best;
          }, "personal");
        }
        // Visited countries layer
        L.geoJSON(names.map(function (n) { return byCountry[n].feature; }), {
          style: function (feature) {
            var st = STYLE[countryType(feature.properties.name)];
            return { color: st.stroke, weight: 1, opacity: 0.8, fillColor: st.fill, fillOpacity: 0.3 };
          },
          onEachFeature: function (feature, layer) {
            var c = byCountry[feature.properties.name];
            layer.bindTooltip(esc(feature.properties.name) + " (" + c.places.length + " place" + (c.places.length > 1 ? "s" : "") + ")", { sticky: true });
            // Zoom on the country's places (not its shape: France's includes French Guiana)
            layer.on("click", function () {
              var b = L.latLngBounds(c.places.map(function (p) { return [p.lat, p.lon]; }));
              map.fitBounds(b.pad(0.5), { maxZoom: 9 });
            });
          },
        }).addTo(map);

        // Places layer: personal, then work, then lived dots on top (slightly larger)
        places.slice().sort(function (a, b) { return DRAW[typeOf(a)] - DRAW[typeOf(b)]; }).forEach(function (p) {
          var t = typeOf(p), st = STYLE[t];
          L.circleMarker([p.lat, p.lon], { radius: t === "lived" ? 7 : 5, color: st.dot, weight: 1.5, fillColor: st.fill, fillOpacity: 1 })
            .bindTooltip(
              "<b>" + esc(p.name) + "</b>" +
              (p.date ? ' <span class="travel-date">' + esc(p.date) + "</span>" : "") +
              (p.description ? '<br><span class="travel-desc">' + esc(p.description) + "</span>" : ""),
              { direction: "top", className: "travel-tooltip" })
            .addTo(map);
        });

        function count(t) { return places.filter(function (p) { return typeOf(p) === t; }).length; }
        document.getElementById("travel-summary").textContent =
          places.length + " places (" + count("lived") + " lived in, " + count("work") + " for work, " +
          count("personal") + " personal) in " + names.length + " countries.";
        document.getElementById("travel-countries").textContent = names.join(" · ");
        if (unknown.length) console.warn("travel: no country found for", unknown.map(function (p) { return p.name; }));
        window.TRAVEL_RESULT = { countries: names, unknown: unknown.map(function (p) { return p.name; }) };
      })
      .catch(function (e) {
        document.getElementById("travel-summary").textContent = "Could not load the country borders.";
        console.error(e);
      });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

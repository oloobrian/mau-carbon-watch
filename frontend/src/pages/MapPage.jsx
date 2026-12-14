import { useEffect } from "react";
import { MapContainer, TileLayer, LayersControl, useMap } from "react-leaflet";
import { useResult } from "./ResultContext";
import { Card, InfoHint } from "../components/ui";

const { BaseLayer, Overlay } = LayersControl;

// Mau Forest Complex approximate center (fallback before any prediction).
const MAU_CENTER = [-0.55, 35.75];

// Zoom the map to the selected block once a result with bounds is available.
function FitBounds({ bounds }) {
  const map = useMap();
  useEffect(() => {
    if (bounds) map.fitBounds(bounds, { padding: [24, 24] });
  }, [bounds, map]);
  return null;
}

const LEGEND = [
  { c: "bg-green-500", label: "Gain", tip: "Modelled carbon density rose here (t C/ha, current > previous)." },
  { c: "bg-yellow-400", label: "Stable", tip: "Little modelled carbon change between the two months." },
  { c: "bg-red-500", label: "Loss", tip: "Modelled carbon density fell here — a loss hotspot to inspect." },
];

export default function MapPage() {
  const { result } = useResult();
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Carbon gain / loss map</h1>
        <p className="mt-1 text-sm text-slate-500">
          Per-pixel <strong>modelled carbon change</strong> (t C/ha, current − previous). The
          XGBoost model is distilled into an Earth Engine model so it runs per pixel. Switch
          between Streets and Satellite with the layers control (top-right).
          {!result?.map_tile_url && " Run a prediction to load the layer (real mode only)."}
        </p>
      </div>

      <Card className="overflow-hidden">
        <MapContainer center={MAU_CENTER} zoom={9} style={{ height: 500 }}>
          <FitBounds bounds={result?.bounds} />
          <LayersControl position="topright">
            <BaseLayer checked name="Streets">
              <TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            </BaseLayer>
            <BaseLayer name="Satellite">
              <TileLayer
                attribution="Tiles &copy; Esri — Source: Esri, Maxar, Earthstar Geographics"
                url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                maxZoom={19}
              />
            </BaseLayer>
            {result?.map_tile_url && (
              <Overlay checked name="Carbon change (NDVI)">
                <TileLayer url={result.map_tile_url} opacity={0.75} />
              </Overlay>
            )}
          </LayersControl>
        </MapContainer>
      </Card>

      <div className="flex flex-wrap items-center gap-5 text-sm text-slate-600">
        {LEGEND.map((l) => (
          <span key={l.label} className="inline-flex items-center gap-1.5">
            <span className={`inline-block h-3 w-3 rounded ${l.c}`} />
            {l.label}
            <InfoHint text={l.tip} />
          </span>
        ))}
      </div>
    </div>
  );
}

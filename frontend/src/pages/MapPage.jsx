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
  { c: "bg-green-500", label: "Positive change", tip: "The surrogate estimates higher carbon density." },
  { c: "bg-yellow-400", label: "Near zero", tip: "The surrogate estimates little change between periods." },
  { c: "bg-red-500", label: "Negative change", tip: "Review potential declines alongside imagery and field evidence." },
];

export default function MapPage() {
  const { result } = useResult();
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Carbon gain / loss map</h1>
        <p className="mt-1 text-sm text-slate-500">
          The live layer uses a Random Forest surrogate trained on XGBoost predictions.
          It shows approximate density change across the shared imagery footprint.
        </p>
      </div>

      {!result?.map_tile_url && (
        <p className="text-sm text-slate-600">
          {result?.demo ? "The synthetic demo shows only the basemap." : "The modeled overlay is unavailable for this view."}
        </p>
      )}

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
              <Overlay checked name="Density change (Random Forest surrogate)">
                <TileLayer url={result.map_tile_url} opacity={0.75} />
              </Overlay>
            )}
          </LayersControl>
        </MapContainer>
      </Card>

      {result?.map_tile_url && <div className="flex flex-wrap items-center gap-5 text-sm text-slate-600">
        {LEGEND.map((l) => (
          <span key={l.label} className="inline-flex items-center gap-1.5">
            <span className={`inline-block h-3 w-3 rounded ${l.c}`} />
            {l.label}
            <InfoHint text={l.tip} />
          </span>
        ))}
      </div>}
    </div>
  );
}

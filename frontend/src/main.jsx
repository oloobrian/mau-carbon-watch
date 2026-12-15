import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import Prediction from "./pages/Prediction";
import Dashboard from "./pages/Dashboard";
import MapPage from "./pages/MapPage";
import Report from "./pages/Report";
import Admin from "./pages/Admin";
import { ResultProvider } from "./pages/ResultContext";
import "./index.css";

const NAV = [
  { to: "/", label: "Predict", end: true },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/map", label: "Map" },
  { to: "/report", label: "Report" },
  { to: "/admin", label: "Admin" },
];

function Nav() {
  const cls = ({ isActive }) =>
    `rounded-lg px-3 py-1.5 text-sm font-medium ${
      isActive ? "bg-green-800 text-white shadow-sm" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
    }`;
  return (
    <header className="sticky top-0 z-[1000] border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-5xl flex-col items-start gap-2 px-4 py-3 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
        <NavLink to="/" className="flex items-center gap-2">
          <span aria-hidden="true" className="text-xl">🌲</span>
          <span className="font-bold tracking-tight text-slate-900">Mau Carbon Watch</span>
        </NavLink>
        <nav aria-label="Primary navigation" className="flex flex-wrap items-center gap-1">
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} end={n.end} className={cls}>
              {n.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}

function Footer() {
  return (
    <footer className="mx-auto max-w-5xl px-4 py-8 text-center text-xs text-slate-600">
      Mau Carbon Watch · Sentinel-2 + ML carbon monitoring for the Mau Forest Complex
    </footer>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <ResultProvider>
        <div className="flex min-h-screen flex-col">
          <Nav />
          <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8">
            <Routes>
              <Route path="/" element={<Prediction />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/map" element={<MapPage />} />
              <Route path="/report" element={<Report />} />
              <Route path="/admin" element={<Admin />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </ResultProvider>
    </BrowserRouter>
  </React.StrictMode>
);

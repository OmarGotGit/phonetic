import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
import Placement from "./pages/cases/Placement";
import PlacementResult from "./pages/cases/PlacementResult";
import TrialSession from "./pages/cases/TrialSession";
import { STORAGE_KEYS } from "./storage";
import "./App.css";

function CasesRedirect() {
  const done = localStorage.getItem(STORAGE_KEYS.PLACEMENT_DONE);
  return <Navigate to={done ? "/cases/session" : "/cases/placement"} replace />;
}

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="cases" element={<CasesRedirect />} />
        <Route path="cases/placement" element={<Placement />} />
        <Route path="cases/placement/result" element={<PlacementResult />} />
        <Route path="cases/session" element={<TrialSession />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default App;

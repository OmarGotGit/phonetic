import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
import PerceptionTraining from "./pages/perception/PerceptionTraining";
import Placement from "./pages/cases/Placement";
import PlacementResult from "./pages/cases/PlacementResult";
import TrialSession from "./pages/cases/TrialSession";
import "./App.css";

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="perception" element={<PerceptionTraining />} />
        <Route
          path="cases"
          element={<Navigate to="/cases/placement" replace />}
        />
        <Route path="cases/placement" element={<Placement />} />
        <Route path="cases/placement/result" element={<PlacementResult />} />
        <Route path="cases/session" element={<TrialSession />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default App;

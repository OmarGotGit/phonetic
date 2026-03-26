import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
import PerceptionTraining from "./pages/perception/PerceptionTraining";
import "./App.css";

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="perception" element={<PerceptionTraining />} />
        <Route
          path="cases"
          element={
            <div className="screen">
              <h1>Gender Training</h1>
              <p>Coming soon</p>
            </div>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default App;

import { Link } from "react-router-dom";

export default function Home() {
  return (
    <div className="screen">
      <h1>Phonetic</h1>
      <p>German pronunciation trainer for Arabic speakers</p>
      <div className="buttons" style={{ marginTop: 16 }}>
        <Link to="/perception" className="btn">
          Perception Training
        </Link>
        <Link to="/cases" className="btn btn-primary">
          Gender Training
        </Link>
      </div>
    </div>
  );
}

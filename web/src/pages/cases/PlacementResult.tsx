import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { STORAGE_KEYS } from "../../storage";
import type { PlacementResult as PlacementResultType } from "../../types/cases";

export default function PlacementResult() {
  const [result, setResult] = useState<PlacementResultType | null>(null);

  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEYS.PLACEMENT_RESULT);
    if (stored) {
      setResult(JSON.parse(stored));
    }
  }, []);

  if (!result) {
    return (
      <div className="screen">
        <p>No placement result found.</p>
        <Link to="/cases/placement" className="btn btn-primary">
          Take Placement Test
        </Link>
      </div>
    );
  }

  return (
    <div className="screen">
      <h1>Ready to Start</h1>
      <p>
        In Arabic, there is one article: <strong>al-</strong> (ال).
      </p>
      <p>
        In German, there are three: <strong>der</strong>, <strong>die</strong>,{" "}
        <strong>das</strong>.
      </p>
      <p style={{ marginTop: 16 }}>
        {result.neuter_boost
          ? "We will give extra attention to das-nouns (neuter) — the trickiest category."
          : "You already have a sense for the three genders. Let's sharpen it."}
      </p>
      <Link
        to="/cases/session"
        className="btn btn-primary"
        style={{ marginTop: 24 }}
      >
        Start Training
      </Link>
    </div>
  );
}

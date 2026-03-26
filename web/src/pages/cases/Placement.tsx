import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { getPlacementNouns, submitPlacement } from "../../api/cases";
import { useSessionKey } from "../../hooks/useSessionKey";
import { STORAGE_KEYS } from "../../storage";
import type { PlacementNoun, PlacementAnswer } from "../../types/cases";

const FEEDBACK_DELAY_MS = 1500;
const CORRECT_FLASH_MS = 200;

type Article = "der" | "die" | "das";

const ARTICLE_FOR_GENDER: Record<string, Article> = {
  M: "der",
  F: "die",
  N: "das",
};

export default function Placement() {
  const sessionKey = useSessionKey();
  const navigate = useNavigate();
  const [nouns, setNouns] = useState<PlacementNoun[]>([]);
  const [current, setCurrent] = useState(0);
  const [answers, setAnswers] = useState<PlacementAnswer[]>([]);
  const [feedback, setFeedback] = useState<{
    correct: boolean;
    expected: string;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const done = localStorage.getItem(STORAGE_KEYS.PLACEMENT_DONE);
    if (done) {
      navigate("/cases/placement/result", { replace: true });
      return;
    }
    getPlacementNouns()
      .then(setNouns)
      .catch((e) => setError(e.message));
  }, [navigate]);

  const handleAnswer = useCallback(
    (given: Article) => {
      if (feedback || current >= nouns.length) return;

      const noun = nouns[current];
      const answer: PlacementAnswer = { noun_id: noun.id, given };
      const newAnswers = [...answers, answer];
      setAnswers(newAnswers);

      // We don't know the correct answer client-side, so show a brief neutral flash
      // Actually, we can infer from the response later — for now, just advance
      setFeedback({ correct: true, expected: given }); // placeholder
      const delay = CORRECT_FLASH_MS;

      setTimeout(() => {
        setFeedback(null);
        if (current + 1 >= nouns.length) {
          // Submit all answers
          submitPlacement(sessionKey, newAnswers)
            .then((result) => {
              localStorage.setItem(STORAGE_KEYS.PLACEMENT_DONE, "true");
              localStorage.setItem(
                STORAGE_KEYS.PLACEMENT_RESULT,
                JSON.stringify(result),
              );
              navigate("/cases/placement/result");
            })
            .catch((e) => setError(e.message));
        } else {
          setCurrent(current + 1);
        }
      }, delay);
    },
    [feedback, current, nouns, answers, sessionKey, navigate],
  );

  if (error) {
    return (
      <div className="screen">
        <p className="error">{error}</p>
      </div>
    );
  }

  if (nouns.length === 0) {
    return (
      <div className="screen">
        <p className="progress">Loading...</p>
      </div>
    );
  }

  const noun = nouns[current];

  return (
    <div className="screen">
      <p className="progress">
        {current + 1} / {nouns.length}
      </p>
      <div className="words">
        <span className="word">{noun.word}</span>
      </div>
      {feedback ? (
        <div className="buttons">
          <button className="btn" disabled>
            der
          </button>
          <button className="btn" disabled>
            die
          </button>
          <button className="btn" disabled>
            das
          </button>
        </div>
      ) : (
        <div className="buttons">
          <button className="btn" onClick={() => handleAnswer("der")}>
            der
          </button>
          <button className="btn" onClick={() => handleAnswer("die")}>
            die
          </button>
          <button className="btn" onClick={() => handleAnswer("das")}>
            das
          </button>
        </div>
      )}
    </div>
  );
}

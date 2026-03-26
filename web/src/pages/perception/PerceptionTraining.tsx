import { useState, useEffect, useCallback } from "react";
import { apiFetch } from "../../api/client";

// --- Types ---

interface MinimalPair {
  id: number;
  word_a: string;
  word_b: string;
}

type Presented = "same_a" | "same_b" | "different";
type Answer = "same" | "different";

interface TrialSetup {
  pair: MinimalPair;
  presented: Presented;
  displayLeft: string;
  displayRight: string;
}

interface TrialResult {
  correct: boolean;
}

interface SessionResponse {
  id: number;
  correct_count: number;
  completed: boolean;
  score_pct: number;
  passed: boolean;
}

// --- Constants ---

const TRIALS_PER_SESSION = 20;
const FEEDBACK_DELAY_MS = 1500;

// --- Helpers ---

function pickRandom<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

function buildTrial(pairs: MinimalPair[]): TrialSetup {
  const pair = pickRandom(pairs);
  const roll = Math.random();
  let presented: Presented;
  if (roll < 0.175) {
    presented = "same_a";
  } else if (roll < 0.35) {
    presented = "same_b";
  } else {
    presented = "different";
  }

  let displayLeft: string;
  let displayRight: string;
  if (presented === "same_a") {
    displayLeft = pair.word_a;
    displayRight = pair.word_a;
  } else if (presented === "same_b") {
    displayLeft = pair.word_b;
    displayRight = pair.word_b;
  } else {
    displayLeft = pair.word_a;
    displayRight = pair.word_b;
  }

  return { pair, presented, displayLeft, displayRight };
}

// --- Component ---

type Phase = "start" | "trial" | "feedback" | "results";

export default function PerceptionTraining() {
  const [pairs, setPairs] = useState<MinimalPair[]>([]);
  const [error, setError] = useState<string | null>(null);

  const [phase, setPhase] = useState<Phase>("start");
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [trialIndex, setTrialIndex] = useState(0);
  const [currentTrial, setCurrentTrial] = useState<TrialSetup | null>(null);
  const [lastCorrect, setLastCorrect] = useState<boolean | null>(null);
  const [results, setResults] = useState<SessionResponse | null>(null);

  useEffect(() => {
    apiFetch<MinimalPair[]>("/minimal-pairs/")
      .then((data) => setPairs(data))
      .catch((e) => setError(e.message));
  }, []);

  const startSession = useCallback(async () => {
    setError(null);
    try {
      const session = await apiFetch<SessionResponse>("/sessions/", {
        method: "POST",
      });
      setSessionId(session.id);
      setTrialIndex(0);
      setResults(null);
      setCurrentTrial(buildTrial(pairs));
      setPhase("trial");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Unknown error");
    }
  }, [pairs]);

  const submitAnswer = useCallback(
    async (answer: Answer) => {
      if (!currentTrial || sessionId === null) return;

      try {
        const trial = await apiFetch<TrialResult>(
          `/sessions/${sessionId}/trials/`,
          {
            method: "POST",
            body: JSON.stringify({
              pair: currentTrial.pair.id,
              presented: currentTrial.presented,
              answer,
            }),
          },
        );
        setLastCorrect(trial.correct);
        setPhase("feedback");

        setTimeout(() => {
          const nextIndex = trialIndex + 1;
          if (nextIndex >= TRIALS_PER_SESSION) {
            apiFetch<SessionResponse>(`/sessions/${sessionId}/`)
              .then((session) => {
                setResults(session);
                setPhase("results");
              })
              .catch((e) =>
                setError(e instanceof Error ? e.message : "Unknown error"),
              );
          } else {
            setTrialIndex(nextIndex);
            setCurrentTrial(buildTrial(pairs));
            setPhase("trial");
          }
        }, FEEDBACK_DELAY_MS);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Unknown error");
      }
    },
    [currentTrial, sessionId, trialIndex, pairs],
  );

  if (error) {
    return (
      <div className="screen">
        <p className="error">{error}</p>
        <button className="btn" onClick={() => setError(null)}>
          Dismiss
        </button>
      </div>
    );
  }

  if (phase === "start") {
    return (
      <div className="screen">
        <h1>Same or Different?</h1>
        <p>Listen to two words and decide if they are the same or different.</p>
        <button
          className="btn btn-primary"
          onClick={startSession}
          disabled={pairs.length === 0}
        >
          Start Training
        </button>
        {pairs.length === 0 && <p className="progress">Loading pairs...</p>}
      </div>
    );
  }

  if (phase === "trial" && currentTrial) {
    return (
      <div className="screen">
        <p className="progress">
          {trialIndex + 1} / {TRIALS_PER_SESSION}
        </p>
        <div className="words">
          <span className="word">{currentTrial.displayLeft}</span>
          <span className="word-separator">/</span>
          <span className="word">{currentTrial.displayRight}</span>
        </div>
        <div className="buttons">
          <button className="btn" onClick={() => submitAnswer("same")}>
            Same
          </button>
          <button className="btn" onClick={() => submitAnswer("different")}>
            Different
          </button>
        </div>
      </div>
    );
  }

  if (phase === "feedback") {
    return (
      <div className="screen">
        <p className="progress">
          {trialIndex + 1} / {TRIALS_PER_SESSION}
        </p>
        <div className="words">
          <span className="word">{currentTrial?.displayLeft}</span>
          <span className="word-separator">/</span>
          <span className="word">{currentTrial?.displayRight}</span>
        </div>
        <p
          className={`feedback ${lastCorrect ? "feedback-correct" : "feedback-incorrect"}`}
        >
          {lastCorrect ? "Correct!" : "Not quite -- listen again next time"}
        </p>
      </div>
    );
  }

  if (phase === "results" && results) {
    return (
      <div className="screen">
        <h1>Results</h1>
        <p className="score">
          {results.correct_count} / {TRIALS_PER_SESSION}
        </p>
        <p
          className={`result-label ${results.passed ? "result-pass" : "result-fail"}`}
        >
          {results.passed
            ? "Great ear! You passed."
            : "Keep practicing -- you are getting closer."}
        </p>
        <button className="btn btn-primary" onClick={startSession}>
          Try Again
        </button>
      </div>
    );
  }

  return null;
}

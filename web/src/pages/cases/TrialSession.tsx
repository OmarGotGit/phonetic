import { useState, useEffect, useCallback } from "react";
import { createSession, getNextTrial, submitAnswer } from "../../api/cases";
import { useSessionKey } from "../../hooks/useSessionKey";
import AudioGenderSort from "../../components/trial/AudioGenderSort";
import TrialFeedback from "../../components/trial/TrialFeedback";
import SessionResults from "../../components/trial/SessionResults";
import type {
  AnswerFeedback,
  AnswerResponse,
  Placement,
  TrialNoun,
} from "../../types/cases";
import "../../styles/trial.css";

const TRIALS_PER_SESSION = 10;
const FEEDBACK_DELAY_MS = 2000;

type Phase = "loading" | "trial" | "feedback" | "results";

interface TrialResult {
  feedback: AnswerFeedback[];
  hints?: { noun_id: number; word: string; hint: string }[];
}

export default function TrialSession() {
  const sessionKey = useSessionKey();
  const [phase, setPhase] = useState<Phase>("loading");
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [trialIndex, setTrialIndex] = useState(0);
  const [nouns, setNouns] = useState<TrialNoun[]>([]);
  const [lastResult, setLastResult] = useState<TrialResult | null>(null);
  const [totalCorrect, setTotalCorrect] = useState(0);
  const [totalAnswered, setTotalAnswered] = useState(0);
  const [missedNouns, setMissedNouns] = useState<AnswerFeedback[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    createSession(sessionKey)
      .then((session) => {
        setSessionId(session.id);
        return getNextTrial(session.id);
      })
      .then((trial) => {
        setNouns(trial.nouns);
        setPhase("trial");
      })
      .catch((e) => setError(e.message));
  }, [sessionKey]);

  const handleSubmit = useCallback(
    async (placements: Placement[]) => {
      if (sessionId === null) return;

      try {
        const response: AnswerResponse = await submitAnswer(
          sessionId,
          placements,
        );
        const correct = response.results.filter((r) => r.is_correct).length;
        setTotalCorrect((prev) => prev + correct);
        setTotalAnswered((prev) => prev + response.results.length);
        setMissedNouns((prev) => [
          ...prev,
          ...response.results.filter((r) => !r.is_correct),
        ]);
        setLastResult({
          feedback: response.results,
          hints: response.hints,
        });
        setPhase("feedback");

        setTimeout(async () => {
          const nextIndex = trialIndex + 1;
          if (nextIndex >= TRIALS_PER_SESSION) {
            setPhase("results");
          } else {
            try {
              const trial = await getNextTrial(sessionId);
              setNouns(trial.nouns);
              setTrialIndex(nextIndex);
              setPhase("trial");
            } catch (e) {
              setError(e instanceof Error ? e.message : "Unknown error");
            }
          }
        }, FEEDBACK_DELAY_MS);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Unknown error");
      }
    },
    [sessionId, trialIndex],
  );

  const handleRestart = useCallback(() => {
    setPhase("loading");
    setTrialIndex(0);
    setTotalCorrect(0);
    setTotalAnswered(0);
    setMissedNouns([]);
    setLastResult(null);

    createSession(sessionKey)
      .then((session) => {
        setSessionId(session.id);
        return getNextTrial(session.id);
      })
      .then((trial) => {
        setNouns(trial.nouns);
        setPhase("trial");
      })
      .catch((e) => setError(e.message));
  }, [sessionKey]);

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

  if (phase === "loading") {
    return (
      <div className="screen">
        <p className="progress">Loading...</p>
      </div>
    );
  }

  if (phase === "trial") {
    return (
      <div className="screen">
        <p className="progress">
          Trial {trialIndex + 1} / {TRIALS_PER_SESSION}
        </p>
        <AudioGenderSort nouns={nouns} onSubmit={handleSubmit} />
      </div>
    );
  }

  if (phase === "feedback" && lastResult) {
    return (
      <div className="screen">
        <p className="progress">
          Trial {trialIndex + 1} / {TRIALS_PER_SESSION}
        </p>
        <TrialFeedback
          feedback={lastResult.feedback}
          hints={lastResult.hints}
        />
      </div>
    );
  }

  if (phase === "results") {
    return (
      <SessionResults
        totalCorrect={totalCorrect}
        totalAnswered={totalAnswered}
        missedNouns={missedNouns}
        onRestart={handleRestart}
      />
    );
  }

  return null;
}

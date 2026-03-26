import type { AnswerFeedback } from "../../types/cases";

interface Props {
  totalCorrect: number;
  totalAnswered: number;
  missedNouns: AnswerFeedback[];
  onRestart: () => void;
}

export default function SessionResults({
  totalCorrect,
  totalAnswered,
  missedNouns,
  onRestart,
}: Props) {
  const pct =
    totalAnswered > 0 ? Math.round((totalCorrect / totalAnswered) * 100) : 0;

  // Deduplicate missed nouns by noun_id, keeping the last occurrence
  const uniqueMissed = Array.from(
    new Map(missedNouns.map((m) => [m.noun_id, m])).values(),
  );

  return (
    <div className="screen">
      <h1>Session Complete</h1>
      <p className="score">
        {totalCorrect} / {totalAnswered}
      </p>
      <p className="result-label">{pct}% correct</p>

      {uniqueMissed.length > 0 && (
        <div className="missed-list">
          <h2>Review these</h2>
          {uniqueMissed.map((m) => (
            <div key={m.noun_id} className="missed-item">
              <span className="missed-word">
                {m.expected} {m.word}
              </span>
              <span className="missed-you-said">you said: {m.given}</span>
            </div>
          ))}
        </div>
      )}

      <button
        className="btn btn-primary"
        onClick={onRestart}
        style={{ marginTop: 24 }}
      >
        Try Again
      </button>
    </div>
  );
}

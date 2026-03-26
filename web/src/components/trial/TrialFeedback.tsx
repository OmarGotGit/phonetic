import type { AnswerFeedback, Hint } from "../../types/cases";

interface Props {
  feedback: AnswerFeedback[];
  hints?: Hint[];
}

export default function TrialFeedback({ feedback, hints }: Props) {
  return (
    <div className="trial-feedback">
      <div className="feedback-cards">
        {feedback.map((f) => (
          <div
            key={f.noun_id}
            className={`feedback-card ${f.is_correct ? "feedback-card-correct" : "feedback-card-incorrect"}`}
          >
            <span className="feedback-card-word">{f.word}</span>
            <span className="feedback-card-result">
              {f.is_correct ? (
                f.expected
              ) : (
                <>
                  <span className="feedback-wrong">{f.given}</span>
                  {" → "}
                  <span className="feedback-correct-article">{f.expected}</span>
                </>
              )}
            </span>
          </div>
        ))}
      </div>
      {hints && hints.length > 0 && (
        <div className="trial-hints">
          {hints.map((h) => (
            <p key={h.noun_id} className="trial-hint">
              {h.hint}
            </p>
          ))}
        </div>
      )}
    </div>
  );
}

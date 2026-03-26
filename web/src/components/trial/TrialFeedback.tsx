import { useEffect } from "react";
import type { AnswerFeedback, Hint } from "../../types/cases";
import { useAudioPlayer } from "../../hooks/useAudioPlayer";

interface Props {
  feedback: AnswerFeedback[];
  hints?: Hint[];
}

function audioUrlForWord(word: string) {
  return `/media/audio/cases/${word.toLowerCase()}.ogg`;
}

export default function TrialFeedback({ feedback, hints }: Props) {
  const { play, playingUrl } = useAudioPlayer();

  useEffect(() => {
    let cancelled = false;
    async function playIncorrect() {
      for (const f of feedback) {
        if (cancelled || f.is_correct) continue;
        try {
          await play(audioUrlForWord(f.word));
        } catch {
          // skip if audio fails
        }
        if (cancelled) break;
        await new Promise((r) => setTimeout(r, 500));
      }
    }
    playIncorrect();
    return () => {
      cancelled = true;
    };
  }, [feedback]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="trial-feedback">
      <div className="feedback-cards">
        {feedback.map((f) => (
          <div
            key={f.noun_id}
            className={`feedback-card ${f.is_correct ? "feedback-card-correct" : "feedback-card-incorrect"}${playingUrl === audioUrlForWord(f.word) ? " playing" : ""}`}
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
            <button
              className="btn-speaker"
              onClick={() => play(audioUrlForWord(f.word)).catch(() => {})}
              aria-label={`Play ${f.word}`}
            >
              🔊
            </button>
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

import { useState, useEffect, useCallback, useRef } from "react";
import {
  getRandomWord,
  getReferenceAudioUrl,
  submitPractice,
  type WordResponse,
  type PracticeResponse,
} from "./api";
import { useAudioRecorder } from "./useAudioRecorder";

type AppState =
  | "home"
  | "loading"
  | "ready"
  | "recording"
  | "analyzing"
  | "feedback";

function ScoreBadge({ score, color }: { score: number; color: string }) {
  const colorMap: Record<string, string> = {
    green: "#4CAF50",
    yellow: "#FFC107",
    red: "#F44336",
  };
  const bg = colorMap[color] ?? color;
  return (
    <div
      style={{
        width: 90,
        height: 90,
        borderRadius: "50%",
        backgroundColor: bg,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: "0 2px 8px rgba(0,0,0,0.2)",
        margin: "0 auto 16px",
      }}
    >
      <span style={{ color: "#fff", fontSize: 26, fontWeight: 700 }}>
        {Math.round(score * 100)}%
      </span>
    </div>
  );
}

function FeedbackCard({ result }: { result: PracticeResponse }) {
  return (
    <div className="card">
      <ScoreBadge score={result.score} color={result.score_color} />

      <div className="ipa-row">
        <span className="ipa-label">Referenz: </span>
        <span className="ipa-value">/{result.reference_ipa}/</span>
      </div>
      <div className="ipa-row">
        <span className="ipa-label">Erkannt: </span>
        <span className="ipa-value">/{result.predicted_ipa}/</span>
      </div>

      {result.errors.length > 0 && (
        <div className="section">
          <h3>Fehler:</h3>
          {result.errors.map((error, i) => (
            <div key={i} className="error-item">
              <p className="error-text">
                {error.reference != null && error.predicted != null
                  ? `[${error.reference}] → [${error.predicted}]`
                  : error.error_type === "deletion"
                    ? `[${error.reference}] fehlt`
                    : `[${error.predicted}] eingefügt`}
                {" — "}
                {error.description}
              </p>
              {error.articulation_tip && (
                <p className="tip">{error.articulation_tip}</p>
              )}
            </div>
          ))}
        </div>
      )}

      {result.formant_analyses.length > 0 && (
        <div className="section">
          <h3>Vokalanalyse:</h3>
          {result.formant_analyses.map((f, i) => (
            <div key={i} className="formant-item">
              <span className="formant-phoneme">[{f.phoneme}]</span>
              <p className="formant-text">{f.diagnosis_text}</p>
              <p className="formant-values">
                F1: {Math.round(f.f1_measured)} Hz, F2:{" "}
                {Math.round(f.f2_measured)} Hz
              </p>
            </div>
          ))}
        </div>
      )}

      {result.encouragement && (
        <p className="encouragement">{result.encouragement}</p>
      )}
    </div>
  );
}

export default function App() {
  const [state, setState] = useState<AppState>("home");
  const [difficulty, setDifficulty] = useState<number | undefined>(undefined);
  const [word, setWord] = useState<WordResponse | null>(null);
  const [result, setResult] = useState<PracticeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const { isRecording, startRecording, stopRecording } = useAudioRecorder();

  const loadWord = useCallback(async () => {
    setState("loading");
    setResult(null);
    setError(null);
    try {
      const w = await getRandomWord(difficulty);
      setWord(w);
      setState("ready");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Wort konnte nicht geladen werden.",
      );
      setState("ready");
    }
  }, [difficulty]);

  const handleStart = () => {
    loadWord();
  };

  const handlePlay = () => {
    if (!word) return;
    if (audioRef.current) {
      audioRef.current.pause();
    }
    const audio = new Audio(getReferenceAudioUrl(word.german));
    audioRef.current = audio;
    audio.play();
  };

  const handleRecord = async () => {
    if (isRecording) {
      const blob = await stopRecording();
      if (!word) return;
      setState("analyzing");
      try {
        const response = await submitPractice(word.german, blob);
        setResult(response);
        setState("feedback");
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Analyse fehlgeschlagen.",
        );
        setState("ready");
      }
    } else {
      try {
        await startRecording();
        setState("recording");
      } catch {
        setError(
          "Mikrofon-Zugriff verweigert. Bitte erlaube den Zugriff in den Browsereinstellungen.",
        );
      }
    }
  };

  const handleBack = () => {
    if (audioRef.current) audioRef.current.pause();
    setState("home");
    setWord(null);
    setResult(null);
    setError(null);
  };

  useEffect(() => {
    return () => {
      if (audioRef.current) audioRef.current.pause();
    };
  }, []);

  if (state === "home") {
    return (
      <div className="container center-content">
        <h1 className="title">Phonetic</h1>
        <p className="subtitle">Deutscher Aussprachetrainer</p>

        <div className="difficulty-section">
          <p className="section-label">Schwierigkeitsgrad</p>
          <div className="difficulty-row">
            {(
              [
                { label: "Stufe 1", value: 1 },
                { label: "Stufe 2", value: 2 },
                { label: "Stufe 3", value: 3 },
                { label: "Alle", value: undefined },
              ] as const
            ).map((opt) => (
              <button
                key={opt.label}
                className={`diff-btn ${difficulty === opt.value ? "selected" : ""}`}
                onClick={() => setDifficulty(opt.value)}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <button className="primary-btn" onClick={handleStart}>
          Üben
        </button>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="header">
        <button className="back-btn" onClick={handleBack}>
          ← Zurück
        </button>
      </div>

      <div className="scroll-content">
        {state === "loading" && (
          <div className="centered">
            <div className="spinner" />
            <p className="loading-text">Wort wird geladen...</p>
          </div>
        )}

        {error && (
          <div className="centered">
            <p className="error-text">{error}</p>
            <button className="primary-btn small" onClick={loadWord}>
              Erneut versuchen
            </button>
          </div>
        )}

        {word && state !== "loading" && (
          <>
            <div className="word-card">
              <h2 className="word-text">{word.german}</h2>
              <p className="word-ipa">/{word.ipa}/</p>
            </div>

            <div className="controls">
              <button
                className="icon-btn play-btn"
                onClick={handlePlay}
                title="Anhören"
              >
                🔊 Anhören
              </button>
              <button
                className={`icon-btn record-btn ${isRecording ? "recording" : ""}`}
                onClick={handleRecord}
                disabled={state === "analyzing"}
                title={isRecording ? "Stoppen" : "Aufnehmen"}
              >
                {isRecording ? "⏹ Stopp" : "🎤 Aufnehmen"}
              </button>
            </div>

            {state === "analyzing" && (
              <div className="centered">
                <div className="spinner" />
                <p className="loading-text">Wird analysiert...</p>
              </div>
            )}

            {state === "feedback" && result && (
              <>
                <FeedbackCard result={result} />
                <div
                  className="centered"
                  style={{ marginTop: 8, marginBottom: 24 }}
                >
                  <button className="primary-btn" onClick={loadWord}>
                    Nächstes Wort
                  </button>
                </div>
              </>
            )}
          </>
        )}
      </div>
    </div>
  );
}

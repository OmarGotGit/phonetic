const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export interface WordResponse {
  german: string;
  ipa: string;
  difficulty: number;
  target_phonemes: string[];
  translation: string;
}

export interface ErrorDetail {
  position: number;
  error_type: string;
  reference: string | null;
  predicted: string | null;
  description: string;
  is_expected: boolean;
  articulation_tip: string | null;
  example_words: string[];
}

export interface FormantDetail {
  phoneme: string;
  f1_measured: number;
  f2_measured: number;
  diagnosis: string;
  diagnosis_text: string;
}

export interface PracticeResponse {
  word: string;
  recognised_word: string;
  score: number;
  score_color: string;
  reference_ipa: string;
  predicted_ipa: string;
  errors: ErrorDetail[];
  formant_analyses: FormantDetail[];
  encouragement: string;
}

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, options);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(`API-Fehler ${response.status}: ${text}`);
  }
  return response.json();
}

export async function getRandomWord(
  difficulty?: number
): Promise<WordResponse> {
  const params = difficulty != null ? `?difficulty=${difficulty}` : "";
  return apiFetch<WordResponse>(`/api/words/random${params}`);
}

export function getReferenceAudioUrl(word: string): string {
  return `${BASE_URL}/api/audio/reference/${encodeURIComponent(word)}`;
}

export async function submitPractice(
  word: string,
  audioBlob: Blob
): Promise<PracticeResponse> {
  const formData = new FormData();
  formData.append("word", word);
  formData.append("audio", audioBlob, "recording.wav");

  const response = await fetch(`${BASE_URL}/api/practice`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`API-Fehler ${response.status}: ${text}`);
  }

  return response.json();
}

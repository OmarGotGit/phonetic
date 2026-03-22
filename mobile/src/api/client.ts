import * as FileSystem from "expo-file-system/legacy";

// Change this to your backend server address
const BASE_URL = "http://192.168.178.27:8000";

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

export function getReferenceAudioUri(word: string): string {
  return `${BASE_URL}/api/audio/reference/${encodeURIComponent(word)}`;
}

export async function submitPractice(
  word: string,
  audioUri: string
): Promise<PracticeResponse> {
  console.log("submitPractice: uploading", audioUri, "for word", word);

  // Check if file exists first
  const fileInfo = await FileSystem.getInfoAsync(audioUri);
  console.log("File info:", JSON.stringify(fileInfo));

  if (!fileInfo.exists) {
    throw new Error("Aufnahmedatei nicht gefunden: " + audioUri);
  }

  const result = await FileSystem.uploadAsync(
    `${BASE_URL}/api/practice`,
    audioUri,
    {
      httpMethod: "POST",
      uploadType: FileSystem.FileSystemUploadType.MULTIPART,
      fieldName: "audio",
      parameters: { word },
    }
  );

  console.log("Upload result:", result.status, result.body.substring(0, 200));

  if (result.status < 200 || result.status >= 300) {
    throw new Error(`API-Fehler ${result.status}: ${result.body}`);
  }

  return JSON.parse(result.body);
}

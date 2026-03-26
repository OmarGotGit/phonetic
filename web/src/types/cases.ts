export interface Noun {
  id: number;
  word: string;
  gender: "M" | "F" | "N";
  article: string;
}

export interface TrialNoun {
  id: number;
  word: string;
  audio_url: string;
}

export interface TrialResponse {
  nouns: TrialNoun[];
}

export interface Placement {
  noun_id: number;
  bucket: "der" | "die" | "das";
}

export interface AnswerFeedback {
  noun_id: number;
  word: string;
  expected: string;
  given: string;
  is_correct: boolean;
}

export interface PlacementNoun {
  id: number;
  word: string;
}

export interface PlacementAnswer {
  noun_id: number;
  given: "der" | "die" | "das";
}

export interface PlacementResult {
  batch_size: number;
  neuter_boost: boolean;
}

export interface ErrorPattern {
  pattern: string;
  rate: number;
  hint: string;
}

export interface Hint {
  noun_id: number;
  word: string;
  hint: string;
}

export interface AnswerResponse {
  results: AnswerFeedback[];
  error_patterns?: ErrorPattern[];
  hints?: Hint[];
}

export interface CaseSession {
  id: number;
  session_key: string;
  trial_count: number;
  correct_count: number;
  completed: boolean;
  created_at: string;
}

export interface Noun {
  id: number;
  word: string;
  gender: string;
  article: string;
}

export interface TrialNoun {
  id: number;
  word: string;
  audio_url: string | null;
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

export interface CaseSession {
  id: number;
  session_key: string;
  trial_count: number;
  correct_count: number;
  completed: boolean;
  created_at: string;
}

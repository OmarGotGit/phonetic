import { apiFetch } from "./client";
import type {
  AnswerFeedback,
  CaseSession,
  Placement,
  PlacementAnswer,
  PlacementNoun,
  PlacementResult,
  TrialResponse,
} from "../types/cases";

export function createSession(sessionKey: string): Promise<CaseSession> {
  return apiFetch("/cases/sessions/", {
    method: "POST",
    body: JSON.stringify({ session_key: sessionKey }),
  });
}

export function getSession(id: number): Promise<CaseSession> {
  return apiFetch(`/cases/sessions/${id}/`);
}

export function getNextTrial(sessionId: number): Promise<TrialResponse> {
  return apiFetch(`/cases/sessions/${sessionId}/next/`);
}

export function getPlacementNouns(): Promise<PlacementNoun[]> {
  return apiFetch("/cases/placement/nouns/");
}

export function submitPlacement(
  sessionKey: string,
  answers: PlacementAnswer[],
): Promise<PlacementResult> {
  return apiFetch("/cases/placement/submit/", {
    method: "POST",
    body: JSON.stringify({ session_key: sessionKey, answers }),
  });
}

export function submitAnswer(
  sessionId: number,
  placements: Placement[],
): Promise<AnswerFeedback[]> {
  return apiFetch(`/cases/sessions/${sessionId}/answer/`, {
    method: "POST",
    body: JSON.stringify({ placements }),
  });
}

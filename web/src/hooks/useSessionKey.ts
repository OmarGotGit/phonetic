import { useState } from "react";
import { STORAGE_KEYS } from "../storage";

function generateUUID(): string {
  return crypto.randomUUID();
}

export function useSessionKey(): string {
  const [key] = useState(() => {
    const existing = localStorage.getItem(STORAGE_KEYS.SESSION_KEY);
    if (existing) return existing;
    const newKey = generateUUID();
    localStorage.setItem(STORAGE_KEYS.SESSION_KEY, newKey);
    return newKey;
  });
  return key;
}

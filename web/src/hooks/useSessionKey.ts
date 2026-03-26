import { useState } from "react";

const STORAGE_KEY = "phonetic_session_key";

function generateUUID(): string {
  return crypto.randomUUID();
}

export function useSessionKey(): string {
  const [key] = useState(() => {
    const existing = localStorage.getItem(STORAGE_KEY);
    if (existing) return existing;
    const newKey = generateUUID();
    localStorage.setItem(STORAGE_KEY, newKey);
    return newKey;
  });
  return key;
}

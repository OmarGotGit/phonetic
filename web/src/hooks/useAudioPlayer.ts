import { useCallback, useEffect, useRef, useState } from "react";

export function useAudioPlayer() {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playingUrl, setPlayingUrl] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
    };
  }, []);

  const stop = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }
    setIsPlaying(false);
    setPlayingUrl(null);
  }, []);

  const play = useCallback(
    (url: string): Promise<void> => {
      return new Promise((resolve, reject) => {
        stop();

        const audio = new Audio(url);
        audioRef.current = audio;
        setIsPlaying(true);
        setPlayingUrl(url);

        audio.addEventListener("ended", () => {
          setIsPlaying(false);
          setPlayingUrl(null);
          resolve();
        });

        audio.addEventListener("error", () => {
          setIsPlaying(false);
          setPlayingUrl(null);
          reject(new Error(`Failed to play ${url}`));
        });

        audio.play().catch((err) => {
          setIsPlaying(false);
          setPlayingUrl(null);
          reject(err);
        });
      });
    },
    [stop],
  );

  return { play, stop, isPlaying, playingUrl };
}

import { useState, useCallback } from "react";
import type { Placement, TrialNoun } from "../../types/cases";

type Bucket = "der" | "die" | "das";
const BUCKETS: Bucket[] = ["der", "die", "das"];

interface Props {
  nouns: TrialNoun[];
  onSubmit: (placements: Placement[]) => void;
}

export default function AudioGenderSort({ nouns, onSubmit }: Props) {
  const [placements, setPlacements] = useState<Record<number, Bucket>>({});
  const [draggedNoun, setDraggedNoun] = useState<number | null>(null);

  const handleDragStart = useCallback((nounId: number) => {
    setDraggedNoun(nounId);
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
  }, []);

  const handleDrop = useCallback(
    (bucket: Bucket) => {
      if (draggedNoun === null) return;
      setPlacements((prev) => ({ ...prev, [draggedNoun]: bucket }));
      setDraggedNoun(null);
    },
    [draggedNoun],
  );

  const handleTapBucket = useCallback(
    (bucket: Bucket) => {
      // For mobile: place the first unplaced noun into this bucket
      const unplaced = nouns.find((n) => !(n.id in placements));
      if (unplaced) {
        setPlacements((prev) => ({ ...prev, [unplaced.id]: bucket }));
      }
    },
    [nouns, placements],
  );

  const removeFromBucket = useCallback((nounId: number) => {
    setPlacements((prev) => {
      const next = { ...prev };
      delete next[nounId];
      return next;
    });
  }, []);

  const allPlaced = nouns.every((n) => n.id in placements);

  const handleSubmit = useCallback(() => {
    if (!allPlaced) return;
    const result: Placement[] = nouns.map((n) => ({
      noun_id: n.id,
      bucket: placements[n.id],
    }));
    onSubmit(result);
  }, [allPlaced, nouns, placements, onSubmit]);

  const getNounsInBucket = (bucket: Bucket) =>
    nouns.filter((n) => placements[n.id] === bucket);

  const unplacedNouns = nouns.filter((n) => !(n.id in placements));

  return (
    <div className="gender-sort">
      <div className="noun-cards">
        {unplacedNouns.map((noun) => (
          <div
            key={noun.id}
            className="noun-card"
            draggable
            onDragStart={() => handleDragStart(noun.id)}
          >
            <span className="noun-card-word">{noun.word}</span>
          </div>
        ))}
      </div>

      <div className="buckets">
        {BUCKETS.map((bucket) => (
          <div
            key={bucket}
            className={`bucket bucket-${bucket}`}
            onDragOver={handleDragOver}
            onDrop={() => handleDrop(bucket)}
            onClick={() => handleTapBucket(bucket)}
          >
            <span className="bucket-label">{bucket}</span>
            <div className="bucket-contents">
              {getNounsInBucket(bucket).map((noun) => (
                <div
                  key={noun.id}
                  className="bucket-noun"
                  onClick={(e) => {
                    e.stopPropagation();
                    removeFromBucket(noun.id);
                  }}
                >
                  {noun.word}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      <button
        className="btn btn-primary"
        disabled={!allPlaced}
        onClick={handleSubmit}
      >
        Check
      </button>
    </div>
  );
}

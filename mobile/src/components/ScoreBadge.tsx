import React from "react";
import { View, Text, StyleSheet } from "react-native";

interface ScoreBadgeProps {
  score: number;
  color: string;
}

const COLOR_MAP: Record<string, string> = {
  green: "#4CAF50",
  yellow: "#FFC107",
  red: "#F44336",
};

export default function ScoreBadge({ score, color }: ScoreBadgeProps) {
  const backgroundColor = COLOR_MAP[color] ?? "#9E9E9E";
  const percentage = Math.round(score * 100);

  return (
    <View style={[styles.badge, { backgroundColor }]}>
      <Text style={styles.text}>{percentage}%</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    width: 80,
    height: 80,
    borderRadius: 40,
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
    elevation: 4,
  },
  text: {
    color: "#FFFFFF",
    fontSize: 22,
    fontWeight: "bold",
  },
});

import React from "react";
import { View, Text, StyleSheet } from "react-native";

interface WordCardProps {
  word: string;
  ipa: string;
}

export default function WordCard({ word, ipa }: WordCardProps) {
  return (
    <View style={styles.card}>
      <Text style={styles.word}>{word}</Text>
      <Text style={styles.ipa}>/{ipa}/</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 24,
    alignItems: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
    marginHorizontal: 16,
    marginVertical: 12,
  },
  word: {
    fontSize: 36,
    fontWeight: "700",
    color: "#1A1A1A",
    marginBottom: 8,
  },
  ipa: {
    fontSize: 20,
    fontStyle: "italic",
    color: "#666666",
  },
});

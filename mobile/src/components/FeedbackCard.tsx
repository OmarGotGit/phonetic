import React from "react";
import { View, Text, StyleSheet } from "react-native";
import ScoreBadge from "./ScoreBadge";
import type { PracticeResponse } from "../api/client";

interface FeedbackCardProps {
  result: PracticeResponse;
}

export default function FeedbackCard({ result }: FeedbackCardProps) {
  return (
    <View style={styles.card}>
      <View style={styles.scoreContainer}>
        <ScoreBadge score={result.score} color={result.score_color} />
      </View>

      <View style={styles.ipaRow}>
        <Text style={styles.ipaLabel}>Referenz: </Text>
        <Text style={styles.ipaValue}>/{result.reference_ipa}/</Text>
      </View>
      <View style={styles.ipaRow}>
        <Text style={styles.ipaLabel}>Erkannt: </Text>
        <Text style={styles.ipaValue}>/{result.predicted_ipa}/</Text>
      </View>

      {result.errors.length > 0 && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Fehler:</Text>
          {result.errors.map((error, index) => (
            <View key={index} style={styles.errorItem}>
              <Text style={styles.errorText}>
                {error.reference != null && error.predicted != null
                  ? `[${error.reference}] → [${error.predicted}]`
                  : error.error_type === "deletion"
                  ? `[${error.reference}] fehlt`
                  : `[${error.predicted}] eingefügt`}
                {" — "}
                {error.description}
              </Text>
              {error.articulation_tip && (
                <Text style={styles.tip}>{error.articulation_tip}</Text>
              )}
            </View>
          ))}
        </View>
      )}

      {result.formant_analyses.length > 0 && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Vokalanalyse:</Text>
          {result.formant_analyses.map((formant, index) => (
            <View key={index} style={styles.formantItem}>
              <Text style={styles.formantPhoneme}>[{formant.phoneme}]</Text>
              <Text style={styles.formantText}>{formant.diagnosis_text}</Text>
              <Text style={styles.formantValues}>
                F1: {Math.round(formant.f1_measured)} Hz, F2:{" "}
                {Math.round(formant.f2_measured)} Hz
              </Text>
            </View>
          ))}
        </View>
      )}

      {result.encouragement !== "" && (
        <Text style={styles.encouragement}>{result.encouragement}</Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: "#FFFFFF",
    borderRadius: 16,
    padding: 20,
    marginHorizontal: 16,
    marginVertical: 12,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  scoreContainer: {
    alignItems: "center",
    marginBottom: 16,
  },
  ipaRow: {
    flexDirection: "row",
    marginBottom: 4,
  },
  ipaLabel: {
    fontSize: 14,
    color: "#888888",
    fontWeight: "600",
  },
  ipaValue: {
    fontSize: 14,
    color: "#1A1A1A",
    fontStyle: "italic",
  },
  section: {
    marginTop: 16,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: "#1A1A1A",
    marginBottom: 8,
  },
  errorItem: {
    marginBottom: 10,
    paddingLeft: 8,
    borderLeftWidth: 3,
    borderLeftColor: "#F44336",
  },
  errorText: {
    fontSize: 15,
    color: "#333333",
    lineHeight: 22,
  },
  tip: {
    fontSize: 13,
    color: "#777777",
    fontStyle: "italic",
    marginTop: 4,
    paddingLeft: 8,
    lineHeight: 20,
  },
  formantItem: {
    marginBottom: 10,
    paddingLeft: 8,
    borderLeftWidth: 3,
    borderLeftColor: "#2196F3",
  },
  formantPhoneme: {
    fontSize: 16,
    fontWeight: "600",
    color: "#1A1A1A",
  },
  formantText: {
    fontSize: 14,
    color: "#333333",
    marginTop: 2,
    lineHeight: 20,
  },
  formantValues: {
    fontSize: 12,
    color: "#999999",
    marginTop: 2,
  },
  encouragement: {
    marginTop: 16,
    fontSize: 16,
    color: "#4CAF50",
    textAlign: "center",
    fontWeight: "500",
    lineHeight: 24,
  },
});

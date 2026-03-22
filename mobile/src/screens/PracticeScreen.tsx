import React, { useEffect, useState, useCallback } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  ScrollView,
  ActivityIndicator,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";
import {
  getRandomWord,
  submitPractice,
  type WordResponse,
  type PracticeResponse,
} from "../api/client";
import WordCard from "../components/WordCard";
import PlayButton from "../components/PlayButton";
import RecordButton from "../components/RecordButton";
import FeedbackCard from "../components/FeedbackCard";

type Props = NativeStackScreenProps<RootStackParamList, "Practice">;

type PracticeState = "loading" | "ready" | "recording" | "analyzing" | "feedback";

export default function PracticeScreen({ route, navigation }: Props) {
  const { difficulty } = route.params;
  const [state, setState] = useState<PracticeState>("loading");
  const [word, setWord] = useState<WordResponse | null>(null);
  const [result, setResult] = useState<PracticeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadWord = useCallback(async () => {
    setState("loading");
    setResult(null);
    setError(null);
    try {
      const w = await getRandomWord(difficulty);
      setWord(w);
      setState("ready");
    } catch (err) {
      console.error("loadWord error:", err);
      setError(
        err instanceof Error ? err.message : "Wort konnte nicht geladen werden."
      );
      setState("ready");
    }
  }, [difficulty]);

  useEffect(() => {
    loadWord();
  }, [loadWord]);

  const handleRecordingComplete = async (audioUri: string) => {
    if (!word) return;
    setState("analyzing");
    try {
      const response = await submitPractice(word.german, audioUri);
      setResult(response);
      setState("feedback");
    } catch (err) {
      console.error("submitPractice error:", err);
      setError(
        err instanceof Error
          ? err.message
          : "Analyse fehlgeschlagen."
      );
      setState("ready");
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity
          onPress={() => navigation.goBack()}
          style={styles.backButton}
        >
          <Text style={styles.backText}>← Zurück</Text>
        </TouchableOpacity>
      </View>

      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        {state === "loading" && (
          <View style={styles.centered}>
            <ActivityIndicator size="large" color="#2196F3" />
            <Text style={styles.loadingText}>Wort wird geladen...</Text>
          </View>
        )}

        {error && (
          <View style={styles.errorContainer}>
            <Text style={styles.errorText}>{error}</Text>
            <TouchableOpacity style={styles.retryButton} onPress={loadWord}>
              <Text style={styles.retryText}>Erneut versuchen</Text>
            </TouchableOpacity>
          </View>
        )}

        {word && state !== "loading" && (
          <>
            <WordCard word={word.german} ipa={word.ipa} />

            <View style={styles.controls}>
              <PlayButton word={word.german} />
              <RecordButton
                onRecordingComplete={handleRecordingComplete}
                isDisabled={state === "analyzing"}
              />
            </View>

            {state === "analyzing" && (
              <View style={styles.centered}>
                <ActivityIndicator size="large" color="#2196F3" />
                <Text style={styles.loadingText}>Wird analysiert...</Text>
              </View>
            )}

            {state === "feedback" && result && (
              <>
                <FeedbackCard result={result} />
                <TouchableOpacity
                  style={styles.nextButton}
                  onPress={loadWord}
                  activeOpacity={0.8}
                >
                  <Text style={styles.nextButtonText}>
                    Nächstes Wort
                  </Text>
                </TouchableOpacity>
              </>
            )}
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#F5F5F5",
  },
  header: {
    paddingHorizontal: 16,
    paddingTop: 8,
    paddingBottom: 4,
  },
  backButton: {
    paddingVertical: 8,
  },
  backText: {
    fontSize: 16,
    color: "#2196F3",
    fontWeight: "600",
  },
  scrollContent: {
    flexGrow: 1,
    paddingBottom: 32,
  },
  centered: {
    alignItems: "center",
    marginTop: 40,
  },
  loadingText: {
    marginTop: 12,
    fontSize: 16,
    color: "#666666",
  },
  errorContainer: {
    alignItems: "center",
    marginTop: 40,
    paddingHorizontal: 24,
  },
  errorText: {
    fontSize: 16,
    color: "#F44336",
    textAlign: "center",
    marginBottom: 16,
  },
  retryButton: {
    backgroundColor: "#2196F3",
    paddingVertical: 10,
    paddingHorizontal: 24,
    borderRadius: 20,
  },
  retryText: {
    color: "#FFFFFF",
    fontSize: 16,
    fontWeight: "600",
  },
  controls: {
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "flex-start",
    gap: 40,
    marginTop: 24,
    marginBottom: 24,
  },
  nextButton: {
    backgroundColor: "#2196F3",
    paddingVertical: 14,
    paddingHorizontal: 40,
    borderRadius: 25,
    alignSelf: "center",
    marginTop: 8,
    marginBottom: 16,
    shadowColor: "#2196F3",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 4,
    elevation: 3,
  },
  nextButtonText: {
    color: "#FFFFFF",
    fontSize: 18,
    fontWeight: "700",
  },
});

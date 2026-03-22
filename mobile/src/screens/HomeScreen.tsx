import React, { useState } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
} from "react-native";
import type { NativeStackScreenProps } from "@react-navigation/native-stack";
import type { RootStackParamList } from "../../App";

type Props = NativeStackScreenProps<RootStackParamList, "Home">;

const DIFFICULTY_OPTIONS = [
  { label: "Stufe 1", value: 1 },
  { label: "Stufe 2", value: 2 },
  { label: "Stufe 3", value: 3 },
  { label: "Alle", value: undefined },
] as const;

export default function HomeScreen({ navigation }: Props) {
  const [selectedDifficulty, setSelectedDifficulty] = useState<
    number | undefined
  >(undefined);

  const handleStart = () => {
    navigation.navigate("Practice", { difficulty: selectedDifficulty });
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Phonetic</Text>
        <Text style={styles.subtitle}>Deutscher Aussprachetrainer</Text>

        <View style={styles.difficultySection}>
          <Text style={styles.sectionLabel}>Schwierigkeitsgrad</Text>
          <View style={styles.difficultyRow}>
            {DIFFICULTY_OPTIONS.map((option) => (
              <TouchableOpacity
                key={option.label}
                style={[
                  styles.difficultyButton,
                  selectedDifficulty === option.value &&
                    styles.difficultyButtonSelected,
                ]}
                onPress={() => setSelectedDifficulty(option.value)}
                activeOpacity={0.7}
              >
                <Text
                  style={[
                    styles.difficultyText,
                    selectedDifficulty === option.value &&
                      styles.difficultyTextSelected,
                  ]}
                >
                  {option.label}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        <TouchableOpacity
          style={styles.startButton}
          onPress={handleStart}
          activeOpacity={0.8}
        >
          <Text style={styles.startButtonText}>Üben</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#F5F5F5",
  },
  content: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 24,
  },
  title: {
    fontSize: 42,
    fontWeight: "800",
    color: "#1A1A1A",
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 18,
    color: "#666666",
    marginBottom: 48,
  },
  difficultySection: {
    width: "100%",
    marginBottom: 40,
  },
  sectionLabel: {
    fontSize: 16,
    fontWeight: "600",
    color: "#1A1A1A",
    marginBottom: 12,
    textAlign: "center",
  },
  difficultyRow: {
    flexDirection: "row",
    justifyContent: "center",
    gap: 10,
  },
  difficultyButton: {
    paddingVertical: 10,
    paddingHorizontal: 18,
    borderRadius: 20,
    borderWidth: 2,
    borderColor: "#2196F3",
    backgroundColor: "#FFFFFF",
  },
  difficultyButtonSelected: {
    backgroundColor: "#2196F3",
  },
  difficultyText: {
    fontSize: 15,
    fontWeight: "600",
    color: "#2196F3",
  },
  difficultyTextSelected: {
    color: "#FFFFFF",
  },
  startButton: {
    backgroundColor: "#2196F3",
    paddingVertical: 16,
    paddingHorizontal: 64,
    borderRadius: 30,
    shadowColor: "#2196F3",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  startButtonText: {
    color: "#FFFFFF",
    fontSize: 22,
    fontWeight: "700",
  },
});

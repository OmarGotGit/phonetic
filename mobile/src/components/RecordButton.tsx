import React from "react";
import {
  TouchableOpacity,
  Text,
  StyleSheet,
  View,
  Alert,
} from "react-native";
import { useAudioRecorder } from "../hooks/useAudioRecorder";

interface RecordButtonProps {
  onRecordingComplete: (uri: string) => void;
  isDisabled: boolean;
}

export default function RecordButton({
  onRecordingComplete,
  isDisabled,
}: RecordButtonProps) {
  const { isRecording, startRecording, stopRecording } = useAudioRecorder();

  const handlePress = async () => {
    try {
      if (isRecording) {
        const uri = await stopRecording();
        if (uri) {
          console.log("Recording URI:", uri);
          onRecordingComplete(uri);
        } else {
          Alert.alert("Fehler", "Keine Aufnahmedatei gefunden.");
        }
      } else {
        await startRecording();
      }
    } catch (err) {
      console.error("RecordButton error:", err);
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={[
          styles.button,
          isRecording && styles.buttonRecording,
          isDisabled && styles.buttonDisabled,
        ]}
        onPress={handlePress}
        disabled={isDisabled}
        activeOpacity={0.7}
      >
        <Text style={styles.icon}>{isRecording ? "⏹" : "🎤"}</Text>
      </TouchableOpacity>
      <Text style={styles.label}>
        {isRecording ? "Aufnahme..." : "Aufnehmen"}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: "center",
  },
  button: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: "#2196F3",
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#2196F3",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  buttonRecording: {
    backgroundColor: "#F44336",
    shadowColor: "#F44336",
  },
  buttonDisabled: {
    backgroundColor: "#BDBDBD",
    shadowColor: "#BDBDBD",
  },
  icon: {
    fontSize: 32,
  },
  label: {
    marginTop: 8,
    fontSize: 16,
    color: "#1A1A1A",
    fontWeight: "500",
  },
});

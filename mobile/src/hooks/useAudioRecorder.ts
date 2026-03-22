import { useState } from "react";
import { Alert, Linking } from "react-native";
import { useAudioRecorder as useExpoRecorder, AudioModule } from "expo-audio";
import * as FileSystem from "expo-file-system/legacy";

interface UseAudioRecorderResult {
  isRecording: boolean;
  startRecording: () => Promise<void>;
  stopRecording: () => Promise<string | null>;
}

// iOS-compatible WAV recording settings
const WAV_OPTIONS = {
  extension: ".wav",
  sampleRate: 16000,
  numberOfChannels: 1,
  bitRate: 256000,
  outputFormat: "lpcm" as const,
};

export function useAudioRecorder(): UseAudioRecorderResult {
  const [isRecording, setIsRecording] = useState(false);
  const recorder = useExpoRecorder(WAV_OPTIONS);

  const startRecording = async () => {
    const status = await AudioModule.requestRecordingPermissionsAsync();
    if (!status.granted) {
      Alert.alert(
        "Mikrofon nicht erlaubt",
        "Bitte erlaube den Mikrofonzugriff in den Einstellungen.",
        [
          { text: "Abbrechen", style: "cancel" },
          { text: "Einstellungen öffnen", onPress: () => Linking.openSettings() },
        ]
      );
      return;
    }

    await AudioModule.setAudioModeAsync({
      allowsRecording: true,
      playsInSilentMode: true,
    });

    await recorder.prepareToRecordAsync();
    recorder.record();
    setIsRecording(true);
  };

  const stopRecording = async (): Promise<string | null> => {
    if (!isRecording) return null;

    await recorder.stop();
    setIsRecording(false);

    await AudioModule.setAudioModeAsync({
      allowsRecording: false,
      playsInSilentMode: true,
    });

    const uri = recorder.uri;
    console.log("Recorder URI:", uri);

    if (uri) {
      const info = await FileSystem.getInfoAsync(uri);
      console.log("File exists:", info.exists, "size:", info.exists ? info.size : 0);

      // If the .wav file doesn't exist (expo-audio bug), the file might
      // have been saved without extension or with .caf. Try to find it.
      if (!info.exists) {
        // Try without extension
        const baseUri = uri.replace(/\.[^.]+$/, "");
        for (const ext of [".caf", ".m4a", ""]) {
          const altUri = baseUri + ext;
          const altInfo = await FileSystem.getInfoAsync(altUri);
          console.log("Trying", altUri, "exists:", altInfo.exists);
          if (altInfo.exists) {
            return altUri;
          }
        }
        console.error("Recording file not found at any path");
        return null;
      }
    }

    return uri;
  };

  return { isRecording, startRecording, stopRecording };
}

import React, { useState, useEffect } from "react";
import {
  TouchableOpacity,
  Text,
  StyleSheet,
  ActivityIndicator,
  View,
} from "react-native";
import { useAudioPlayer, useAudioPlayerStatus, AudioModule } from "expo-audio";
import { getReferenceAudioUri } from "../api/client";

interface PlayButtonProps {
  word: string;
}

export default function PlayButton({ word }: PlayButtonProps) {
  const [isLoading, setIsLoading] = useState(false);
  const uri = getReferenceAudioUri(word);
  const player = useAudioPlayer({ uri });
  const status = useAudioPlayerStatus(player);

  useEffect(() => {
    // Configure audio session for playback on iOS
    AudioModule.setAudioModeAsync({
      playsInSilentMode: true,
    });
  }, []);

  const isPlaying = status.playing;

  const handlePress = async () => {
    if (isPlaying) {
      player.pause();
      return;
    }

    setIsLoading(true);
    try {
      player.seekTo(0);
      player.play();
    } catch {
      // Silently handle playback errors
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={styles.button}
        onPress={handlePress}
        activeOpacity={0.7}
      >
        {isLoading ? (
          <ActivityIndicator color="#FFFFFF" size="small" />
        ) : (
          <Text style={styles.icon}>{isPlaying ? "⏹" : "🔊"}</Text>
        )}
      </TouchableOpacity>
      <Text style={styles.label}>Anhören</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: "center",
  },
  button: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: "#2196F3",
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#2196F3",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 4,
    elevation: 3,
  },
  icon: {
    fontSize: 24,
  },
  label: {
    marginTop: 6,
    fontSize: 14,
    color: "#1A1A1A",
    fontWeight: "500",
  },
});

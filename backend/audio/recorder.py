"""Record audio from the microphone with automatic silence detection."""

import time
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

from backend.config import (
    CHANNELS,
    MAX_RECORDING_SECONDS,
    SAMPLE_RATE,
    SILENCE_DURATION,
    SILENCE_THRESHOLD,
    TEMP_DIR,
)


def record_user(prompt_text: str = "", debug: bool = False) -> str:
    """Record from the microphone until silence or max duration is reached.

    Returns the path to the saved WAV file (16 kHz, mono, float32).
    """
    TEMP_DIR.mkdir(exist_ok=True)

    if prompt_text:
        print(prompt_text)

    if debug:
        # Show available audio devices
        print("\n[DEBUG] Audio-Geräte:")
        print(sd.query_devices())
        default_dev = sd.query_devices(kind="input")
        print(f"[DEBUG] Standard-Eingabegerät: {default_dev['name']}")
        print(f"[DEBUG] Max Kanäle: {default_dev['max_input_channels']}")
        print(f"[DEBUG] Standard-Samplerate: {default_dev['default_samplerate']}")
        print()

    print("Sprich jetzt... (Aufnahme stoppt automatisch nach einer kurzen Pause)")

    frames: list[np.ndarray] = []
    silent_since: float | None = None
    stop_flag = False
    peak_amplitude = 0.0
    speech_detected = False

    def _callback(indata: np.ndarray, frame_count: int, time_info, status) -> None:
        nonlocal silent_since, stop_flag, peak_amplitude, speech_detected
        if status and debug:
            print(f"[DEBUG] Stream-Status: {status}")
        frames.append(indata.copy())
        amplitude = np.abs(indata).mean()
        peak_amplitude = max(peak_amplitude, amplitude)

        if amplitude >= SILENCE_THRESHOLD:
            speech_detected = True
            silent_since = None
        else:
            if silent_since is None:
                silent_since = time.monotonic()
            # Only stop on silence if we've already detected speech
            elif speech_detected and time.monotonic() - silent_since >= SILENCE_DURATION:
                stop_flag = True

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocksize=1024,
        callback=_callback,
    ):
        start = time.monotonic()
        while not stop_flag and (time.monotonic() - start) < MAX_RECORDING_SECONDS:
            sd.sleep(50)

    duration = time.monotonic() - start
    print("Aufnahme abgeschlossen.")

    audio = np.concatenate(frames, axis=0)

    if debug:
        rms = np.sqrt(np.mean(audio ** 2))
        print(f"[DEBUG] Aufnahmedauer: {duration:.2f}s")
        print(f"[DEBUG] Samples: {len(audio)}")
        print(f"[DEBUG] Spitzenamplitude: {peak_amplitude:.6f}")
        print(f"[DEBUG] RMS: {rms:.6f}")
        print(f"[DEBUG] Stille-Schwellwert: {SILENCE_THRESHOLD}")
        print(f"[DEBUG] Sprache erkannt: {speech_detected}")
        if peak_amplitude < SILENCE_THRESHOLD:
            print("[DEBUG] ⚠️  WARNUNG: Keine Sprache erkannt! "
                  "Mikrofon prüfen oder Schwellwert anpassen.")

    output_path = TEMP_DIR / f"user_{int(time.time())}.wav"
    sf.write(str(output_path), audio, SAMPLE_RATE)

    if debug:
        print(f"[DEBUG] Gespeichert: {output_path}")

    return str(output_path)

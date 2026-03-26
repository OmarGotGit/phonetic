from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from django.conf import settings


class TtsConfigError(Exception):
    pass


class TtsSynthesisError(Exception):
    pass


def synthesize_to_file(ssml: str, output_path: Path) -> Path:
    if not getattr(settings, "AZURE_SPEECH_KEY", None) or settings.AZURE_SPEECH_KEY == "<key>":
        raise TtsConfigError("AZURE_SPEECH_KEY is not configured")

    speech_config = speechsdk.SpeechConfig(
        subscription=settings.AZURE_SPEECH_KEY,
        region=settings.AZURE_SPEECH_REGION,
    )
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
    )

    audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config,
    )

    result = synthesizer.speak_ssml_async(ssml).get()

    if result.reason == speechsdk.ResultReason.Canceled:
        cancellation = result.cancellation_details
        raise TtsSynthesisError(
            f"Synthesis canceled: {cancellation.reason} — {cancellation.error_details}"
        )

    return output_path

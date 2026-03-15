"""JARVIS REPL — text and voice interface (runs outside Docker)."""

from __future__ import annotations

import base64
import io
import struct

import httpx

GATEWAY_URL = "http://localhost:8000"
TIMEOUT = 120.0


def play_audio(audio_b64: str):
    """Decode base64 WAV and play via sounddevice."""
    try:
        import numpy as np  # noqa: F401 (needed by scipy/sounddevice)
        import sounddevice as sd
        from scipy.io import wavfile

        wav_bytes = base64.b64decode(audio_b64)
        sample_rate, data = wavfile.read(io.BytesIO(wav_bytes))
        sd.play(data, sample_rate)
        sd.wait()
    except ImportError:
        print("  [audio playback unavailable — install sounddevice, scipy, numpy]")
    except Exception as e:
        print(f"  [audio playback error: {e}]")


def record_audio() -> bytes:
    """Record audio via push-to-talk. Returns WAV bytes."""
    try:
        import numpy as np
        import sounddevice as sd

        sample_rate = 16000
        print("  Recording... (press Enter to stop)")
        frames = []
        recording = True

        def callback(indata, frame_count, time_info, status):
            if recording:
                frames.append(indata.copy())

        stream = sd.InputStream(samplerate=sample_rate, channels=1, dtype="int16", callback=callback)
        stream.start()
        input()
        recording = False
        stream.stop()
        stream.close()

        if not frames:
            return b""

        audio = np.concatenate(frames, axis=0)

        # Encode as WAV
        buf = io.BytesIO()
        buf.write(b"RIFF")
        data_size = len(audio) * 2
        buf.write(struct.pack("<I", 36 + data_size))
        buf.write(b"WAVE")
        buf.write(b"fmt ")
        buf.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
        buf.write(b"data")
        buf.write(struct.pack("<I", data_size))
        buf.write(audio.tobytes())
        return buf.getvalue()

    except ImportError:
        print("  [recording unavailable — install sounddevice, numpy]")
        return b""
    except Exception as e:
        print(f"  [recording error: {e}]")
        return b""


def send_text(text: str) -> dict:
    """Send text to gateway and return response."""
    with httpx.Client(timeout=TIMEOUT) as client:
        resp = client.post(f"{GATEWAY_URL}/process/text", json={"text": text, "source_node_id": "repl"})
        resp.raise_for_status()
        return resp.json()


def send_audio(wav_bytes: bytes) -> dict:
    """Send audio to gateway and return response."""
    with httpx.Client(timeout=TIMEOUT) as client:
        resp = client.post(
            f"{GATEWAY_URL}/process/audio",
            files={"file": ("recording.wav", wav_bytes, "audio/wav")},
            data={"source_node_id": "repl"},
        )
        resp.raise_for_status()
        return resp.json()


def text_mode():
    """Text input REPL loop."""
    print("\n  JARVIS Text Mode — type your message (Ctrl+C to exit)\n")
    while True:
        try:
            user_input = input("  You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "q"):
                break

            result = send_text(user_input)
            print(f"\n  JARVIS: {result.get('text', 'No response')}\n")

            if result.get("audio_b64"):
                play_audio(result["audio_b64"])

        except KeyboardInterrupt:
            break
        except httpx.ConnectError:
            print("\n  [Cannot connect to gateway — is Docker running?]\n")
        except Exception as e:
            print(f"\n  [Error: {e}]\n")


def voice_mode():
    """Push-to-talk voice REPL loop."""
    print("\n  JARVIS Voice Mode — press Enter to record, Enter to stop (Ctrl+C to exit)\n")
    while True:
        try:
            input("  Press Enter to start recording...")
            wav_bytes = record_audio()
            if not wav_bytes:
                print("  [No audio recorded]")
                continue

            print("  Processing...")
            result = send_audio(wav_bytes)
            print(f"\n  JARVIS: {result.get('text', 'No response')}\n")

            if result.get("audio_b64"):
                play_audio(result["audio_b64"])

        except KeyboardInterrupt:
            break
        except httpx.ConnectError:
            print("\n  [Cannot connect to gateway — is Docker running?]\n")
        except Exception as e:
            print(f"\n  [Error: {e}]\n")


def main():
    print("\n" + "=" * 50)
    print("  J.A.R.V.I.S. — Personal AI Assistant")
    print("=" * 50)
    print("\n  Select mode:")
    print("    1. Text mode")
    print("    2. Voice mode (push-to-talk)")
    print("    q. Quit\n")

    choice = input("  > ").strip()

    if choice == "1":
        text_mode()
    elif choice == "2":
        voice_mode()
    elif choice.lower() == "q":
        pass
    else:
        print("  Invalid choice")
        return

    print("\n  Goodbye, sir.\n")


if __name__ == "__main__":
    main()

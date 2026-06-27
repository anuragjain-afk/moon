# ============================================================
#  modules/voice.py
#  Moon's voice interface.
#
#  Responsibilities:
#    - Text-to-Speech  (Moon speaks responses aloud)
#    - Speech-to-Text  (Microphone → text via Google STT)
#    - Wake word       (Detect "Moon" / "Hey Moon" in background)
#
#  Dependencies (all pre-installed):
#    SpeechRecognition, pyttsx3, pyaudio
# ============================================================

import threading
import queue
import time
import sys

import speech_recognition as sr
import pyttsx3


# ------------------------------------------------------------------
#  Text-to-Speech Engine
# ------------------------------------------------------------------

class TTSEngine:
    """
    Wraps pyttsx3 for text-to-speech.
    Uses Windows SAPI5 — works offline, no API key needed.
    """

    def __init__(self):
        self._engine = pyttsx3.init()
        self._lock   = threading.Lock()
        self._setup()

    def _setup(self):
        voices = self._engine.getProperty("voices")
        # Prefer Microsoft Zira (female) for Moon's voice
        for v in voices:
            if "zira" in v.name.lower() or "female" in v.name.lower():
                self._engine.setProperty("voice", v.id)
                break
        self._engine.setProperty("rate",   175)   # Words per minute
        self._engine.setProperty("volume", 0.95)

    def speak(self, text: str):
        """Speak text aloud. Blocks until speech is complete."""
        with self._lock:
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception as e:
                print(f"  [TTS Error] {str(e)}", file=sys.stderr)

    def set_rate(self, rate: int):
        self._engine.setProperty("rate", rate)

    def set_voice_by_name(self, name_fragment: str):
        for v in self._engine.getProperty("voices"):
            if name_fragment.lower() in v.name.lower():
                self._engine.setProperty("voice", v.id)
                return True
        return False

    def list_voices(self) -> list:
        return [v.name for v in self._engine.getProperty("voices")]


# ------------------------------------------------------------------
#  Speech-to-Text Engine
# ------------------------------------------------------------------

class STTEngine:
    """
    Wraps SpeechRecognition for microphone → text.
    Uses Google's free Web Speech API (needs internet).
    """

    def __init__(self):
        from config import VOICE_MIC_INDEX, VOICE_LANGUAGE
        self.recognizer  = sr.Recognizer()
        self.language    = VOICE_LANGUAGE
        mic_index        = VOICE_MIC_INDEX

        # Use specific mic if configured, else system default
        self.microphone  = (
            sr.Microphone(device_index=mic_index)
            if mic_index is not None
            else sr.Microphone()
        )
        self._calibrate()

    def _calibrate(self):
        print("  [Voice] Calibrating microphone...")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
                # Lower threshold = more sensitive (picks up quieter speech)
                self.recognizer.energy_threshold = max(
                    self.recognizer.energy_threshold, 300
                )
                self.recognizer.dynamic_energy_threshold = True
            print(f"  [Voice] Microphone ready. (energy={self.recognizer.energy_threshold:.0f})")
        except Exception as e:
            print(f"  [Voice] Microphone calibration failed: {str(e)}")

    def listen(self, timeout: float = 6.0, phrase_limit: float = 12.0) -> str | None:
        """
        Listen for one utterance from the microphone.

        Args:
            timeout:      Seconds to wait for speech to start.
            phrase_limit: Max seconds for a single phrase.

        Returns:
            Recognised text string, or None on failure.
        """
        try:
            with self.microphone as source:
                print("  [Voice] Listening...", end="", flush=True)
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_limit,
                )
            print(" done.")

            # Try English first, then with no language constraint
            try:
                text = self.recognizer.recognize_google(audio, language="en-IN")
                return text
            except sr.UnknownValueError:
                # Retry without language constraint
                try:
                    text = self.recognizer.recognize_google(audio)
                    return text
                except sr.UnknownValueError:
                    print("  (could not understand — speak clearly and close to mic)")
                    return None

        except sr.WaitTimeoutError:
            print(" (no speech detected)")
            return None
        except sr.RequestError as e:
            print(f" [STT Error] Network issue: {str(e)}")
            return None
        except Exception as e:
            print(f" [STT Error] {str(e)}")
            return None


# ------------------------------------------------------------------
#  Wake Word Detector (background thread)
# ------------------------------------------------------------------

class WakeWordDetector:
    """
    Runs in a background thread and listens continuously.
    When the wake word is heard, puts a trigger on a queue.

    Usage:
        detector = WakeWordDetector(wake_words=["moon", "hey moon"])
        detector.start()

        # In your main loop:
        if detector.triggered():
            command = detector.get_command()
    """

    def __init__(self, wake_words: list = None, on_wake=None):
        self._wake_words   = [w.lower() for w in (wake_words or ["moon", "hey moon"])]
        self._on_wake      = on_wake      # callback(command_text)
        self._running      = False
        self._thread       = None
        self._trigger_q    = queue.Queue()
        self._recognizer   = sr.Recognizer()
        self._microphone   = sr.Microphone()

    def start(self):
        """Start background listening thread."""
        self._running = True
        self._thread  = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print("  [Wake Word] Listening for: " + " / ".join(f'"{w}"' for w in self._wake_words))

    def stop(self):
        """Stop background listening."""
        self._running = False

    def triggered(self) -> bool:
        """Return True if wake word was just detected."""
        return not self._trigger_q.empty()

    def get_command(self) -> str:
        """Get the command phrase that followed the wake word."""
        try:
            return self._trigger_q.get_nowait()
        except queue.Empty:
            return ""

    def _run(self):
        recognizer = self._recognizer
        with self._microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)

        while self._running:
            try:
                with self._microphone as source:
                    # Short phrase limit for wake word detection
                    audio = recognizer.listen(
                        source, timeout=None, phrase_time_limit=4
                    )
                text = recognizer.recognize_google(audio).lower()

                for wake in self._wake_words:
                    if wake in text:
                        # Extract the command after the wake word
                        idx     = text.find(wake)
                        command = text[idx + len(wake):].strip()
                        self._trigger_q.put(command)
                        if self._on_wake:
                            self._on_wake(command)
                        break
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except sr.RequestError:
                time.sleep(1)
            except Exception:
                time.sleep(0.5)


# ------------------------------------------------------------------
#  High-level VoiceModule (combines TTS + STT + Wake Word)
# ------------------------------------------------------------------

class VoiceModule:
    """
    Public interface for all voice features.
    Instantiate once and use throughout Moon.
    """

    def __init__(self):
        self.tts = None
        try:
            self.tts = TTSEngine()
        except Exception as e:
            print(f"  [Voice] Could not initialize Text-to-Speech: {e}")

        self.stt = None
        try:
            self.stt = STTEngine()
        except Exception as e:
            print(f"  [Voice] Could not initialize Speech-to-Text (mic may be missing/busy): {e}")

        self._wake = None

    def speak(self, text: str):
        """Speak text aloud."""
        if self.tts:
            self.tts.speak(text)
        else:
            print(f"  [Voice Tooltip] TTS not available to speak: {text}")

    def listen(self, timeout: float = 5.0) -> str | None:
        """Listen for one command. Returns text or None."""
        if self.stt:
            return self.stt.listen(timeout=timeout)
        print("  [Voice Tooltip] STT not available.")
        return None

    def listen_and_transcribe(self) -> str | None:
        """Listen and print what was heard."""
        if self.stt:
            text = self.stt.listen()
            if text:
                print(f"  [Heard] \"{text}\"")
            return text
        print("  [Voice Tooltip] STT not available.")
        return None

    def start_wake_word(self, on_wake=None):
        """
        Start background wake word detection.
        on_wake: optional callback(command_text) called when "Moon" is heard.
        """
        if self.stt:
            self._wake = WakeWordDetector(
                wake_words=["moon", "hey moon"],
                on_wake=on_wake,
            )
            self._wake.start()
        else:
            print("  [Voice Tooltip] STT not available for wake word.")

    def stop_wake_word(self):
        if self._wake:
            self._wake.stop()

    def list_voices(self) -> list:
        if self.tts:
            return self.tts.list_voices()
        return []


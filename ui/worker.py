# ui/worker.py
import sys
from PyQt6.QtCore import QThread, pyqtSignal
from modules.ai import AIModule
from modules.intent import detect_intent
from modules.memory import get_memory_summary, add_to_history, load_memory
from moon import _route

class MoonWorker(QThread):
    """
    Worker thread that handles running Moon's pipeline off the GUI thread
    so the window doesn't freeze or lag during network calls.
    """
    message_received = pyqtSignal(str, str)        # role ('user' | 'assistant'), text
    intent_detected = pyqtSignal(str)              # intent name
    recording_state_changed = pyqtSignal(bool)     # True if listening, False otherwise
    voice_error = pyqtSignal(str)                  # Error message during voice operations

    def __init__(self):
        super().__init__()
        self.ai = None
        self.voice = None
        self._pending_query = None
        self._voice_mode_triggered = False
        self._running = True

    def initialize_modules(self):
        """Initialise AI and Voice modules within the worker context."""
        try:
            memory_context = get_memory_summary()
            self.ai = AIModule(memory_context=memory_context)
        except Exception as e:
            print(f"[Worker Error] AI initialization failed: {e}", file=sys.stderr)
            
        try:
            from modules.voice import VoiceModule
            self.voice = VoiceModule()
        except Exception as e:
            print(f"[Worker Error] Voice initialization failed: {e}", file=sys.stderr)

    def submit_query(self, text: str):
        """Queue a text query to be processed."""
        self._pending_query = text
        self._voice_mode_triggered = False

    def trigger_voice(self):
        """Queue a voice recording session."""
        self._voice_mode_triggered = True
        self._pending_query = None

    def stop(self):
        self._running = False

    def run(self):
        # Initialize backend modules in worker thread
        self.initialize_modules()
        
        # Say greeting once initialized
        if self.voice:
            name = load_memory().get("profile", {}).get("name", "")
            if name:
                greeting = f"Welcome back, {name}!"
            else:
                greeting = "Hello! I'm Moon, your personal desktop assistant. How can I help?"
            self.voice.speak(greeting)
        
        while self._running:
            # Check for voice mode trigger
            if self._voice_mode_triggered:
                self._voice_mode_triggered = False
                self._run_voice_cycle()
                
            # Check for pending text query
            elif self._pending_query is not None:
                query = self._pending_query
                self._pending_query = None
                self._process_query(query)
                
            # Sleep briefly to avoid busy-waiting
            self.msleep(50)

    def _run_voice_cycle(self):
        if not self.voice:
            self.voice_error.emit("Voice module not available.")
            return

        self.recording_state_changed.emit(True)
        try:
            # Blocks until audio recorded and transcribed or timeout
            user_input = self.voice.listen_and_transcribe()
        except Exception as e:
            self.voice_error.emit(f"Microphone error: {str(e)}")
            self.recording_state_changed.emit(False)
            return

        self.recording_state_changed.emit(False)

        if user_input:
            self._process_query(user_input)
        else:
            self.voice_error.emit("No speech detected.")

    def _process_query(self, user_input: str):
        # 1. Emit user input message to display in UI immediately
        self.message_received.emit("user", user_input)
        add_to_history("user", user_input)

        try:
            # 2. Detect intent
            result = detect_intent(user_input)
            intent = result["intent"]
            entities = result["entities"]
            
            # Emit intent detected signal
            self.intent_detected.emit(intent)

            # 3. Route and execute
            if not self.ai:
                memory_context = get_memory_summary()
                self.ai = AIModule(memory_context=memory_context)
                
            response = _route(intent, entities, user_input, self.ai)
            
            # Refresh system prompt if memory might have changed
            if intent in ("remember_info", "recall_info") or "forget" in user_input.lower():
                memory_context = get_memory_summary()
                self.ai.reset(memory_context)

            # 4. Save response to history and emit to UI
            add_to_history("assistant", response)
            self.message_received.emit("assistant", response)

            # 5. Speak response if voice module is initialized
            if self.voice:
                self.voice.speak(response)

        except Exception as e:
            error_msg = f"[Error]: {str(e)}"
            self.message_received.emit("assistant", error_msg)
            if self.voice:
                self.voice.speak("I encountered an error executing that command.")

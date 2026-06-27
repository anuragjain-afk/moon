# ============================================================
#  modules/ai.py
#  Moon's brain — supports Gemini and Groq as AI providers.
#  Switch providers in config.py by changing AI_PROVIDER.
# ============================================================

from config import (
    AI_PROVIDER,
    GEMINI_API_KEY, GEMINI_MODEL,
    GROQ_API_KEY,   GROQ_MODEL,
    ASSISTANT_NAME,
)

# System prompt that defines Moon's personality
_SYSTEM_PROMPT = f"""You are {ASSISTANT_NAME}, a helpful and intelligent desktop AI assistant.
You are NOT a generic chatbot. You are a personal assistant that helps users with tasks on their Windows computer.
You can open websites, launch apps, manage files, and answer questions.

Guidelines:
- Be concise and clear. Avoid unnecessary filler words.
- Be friendly and natural — like a smart assistant, not a search engine.
- If the user asks you to perform a computer action (open YouTube, launch Notepad, etc.),
  acknowledge it confidently. The system will handle execution separately.
- Remember details the user shares about themselves.
"""


# ------------------------------------------------------------------
#  Gemini backend
# ------------------------------------------------------------------

class _GeminiBackend:
    def __init__(self, memory_context: str = ""):
        from google import genai
        from google.genai import types

        system = _SYSTEM_PROMPT
        if memory_context:
            system += f"\n\nWhat you know about the user:\n{memory_context}"

        client = genai.Client(api_key=GEMINI_API_KEY)
        self._chat = client.chats.create(
            model=GEMINI_MODEL,
            config=types.GenerateContentConfig(system_instruction=system),
        )

    def ask(self, user_input: str) -> str:
        try:
            return self._chat.send_message(user_input).text.strip()
        except Exception as e:
            return f"[Gemini Error] {str(e)}"


# ------------------------------------------------------------------
#  Groq backend
# ------------------------------------------------------------------

class _GroqBackend:
    def __init__(self, memory_context: str = ""):
        from groq import Groq

        system = _SYSTEM_PROMPT
        if memory_context:
            system += f"\n\nWhat you know about the user:\n{memory_context}"

        self._client = Groq(api_key=GROQ_API_KEY)
        self._model  = GROQ_MODEL
        self._history = [{"role": "system", "content": system}]

    def ask(self, user_input: str) -> str:
        try:
            self._history.append({"role": "user", "content": user_input})
            response = self._client.chat.completions.create(
                model=self._model,
                messages=self._history,
            )
            reply = response.choices[0].message.content.strip()
            self._history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            return f"[Groq Error] {str(e)}"


# ------------------------------------------------------------------
#  Public AIModule — picks backend from config
# ------------------------------------------------------------------

class AIModule:
    """
    Unified AI interface. Delegates to Gemini or Groq based on config.AI_PROVIDER.
    """

    def __init__(self, memory_context: str = ""):
        provider = AI_PROVIDER.lower().strip()
        if provider == "gemini":
            self._backend = _GeminiBackend(memory_context)
            print(f"  [AI] Using Gemini ({GEMINI_MODEL})")
        elif provider == "groq":
            self._backend = _GroqBackend(memory_context)
            print(f"  [AI] Using Groq ({GROQ_MODEL})")
        else:
            raise ValueError(f"Unknown AI_PROVIDER: '{provider}'. Use 'gemini' or 'groq'.")

    def ask(self, user_input: str) -> str:
        return self._backend.ask(user_input)

    def reset(self, memory_context: str = ""):
        self.__init__(memory_context)

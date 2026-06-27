"""
Quick microphone diagnostic for Moon.
Run with: python check_mic.py

This will:
1. List all available microphones
2. Try to record 3 seconds of audio
3. Tell you the energy level (how loud it detects)
"""
import speech_recognition as sr

r   = sr.Recognizer()
mic = sr.Microphone()

# List all mics
print("\nAvailable microphones:")
for i, name in enumerate(sr.Microphone.list_microphone_names()):
    print(f"  [{i}] {name}")

print("\nCalibrating...")
with mic as source:
    r.adjust_for_ambient_noise(source, duration=1)
print(f"Energy threshold after calibration: {r.energy_threshold:.1f}")
print("\nSpeak something now (you have 4 seconds)...")

try:
    with mic as source:
        audio = r.listen(source, timeout=4, phrase_time_limit=4)
    print("Audio captured! Trying to recognize...")
    try:
        text = r.recognize_google(audio, language="en-IN")
        print(f"\nRecognized: \"{text}\"")
        print("\n[SUCCESS] Your microphone and Google STT are working!")
    except sr.UnknownValueError:
        print("\n[PARTIAL] Audio captured but speech not understood.")
        print("Try: speak louder, closer to mic, or check mic settings in Windows.")
    except sr.RequestError as e:
        print(f"\n[ERROR] Google STT network error: {e}")
        print("Check your internet connection.")
except sr.WaitTimeoutError:
    print("\n[ERROR] No audio detected at all.")
    print("Your microphone may not be working. Check Windows Sound Settings.")

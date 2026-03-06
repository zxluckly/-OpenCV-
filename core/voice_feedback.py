import pyttsx3
import threading

class VoiceFeedback:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)
        
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'chinese' in voice.name.lower() or 'zh' in voice.id.lower():
                self.engine.setProperty('voice', voice.id)
                break
        
        self.is_speaking = False
    
    def speak(self, text):
        if self.is_speaking:
            return
        
        def _speak():
            self.is_speaking = True
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except:
                pass
            finally:
                self.is_speaking = False
        
        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()
    
    def stop(self):
        try:
            self.engine.stop()
        except:
            pass

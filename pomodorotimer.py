import time
import threading

class PomodoroTimer:
    def __init__(self, label):
        self.label = label
        self.duration = 25 * 60  
        self.remaining = self.duration
        self.running = False
        self.timer_thread = None

    def start(self):
        self.running = True
        self.remaining = self.duration
        self._tick()

    def _tick(self):
        if self.running and self.remaining > 0:
            mins, secs = divmod(self.remaining, 60)
            time_format = f"Timer: {mins:02d}:{secs:02d}"
            self.label.configure(text=time_format)
            self.remaining -= 1
            
            self.label.after(1000, self._tick)
        elif self.remaining <= 0:
            self.running = False
            self.label.configure(text="Time's up!")
            from backend import speak_text
            speak_text("Time's up! Take a 5-minute break.")

    def stop(self):
        self.running = False

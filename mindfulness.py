import time
import os

class MindfulnessExercise:
    def __init__(self):
        self.steps = [
            ("5 Things You See", 5, "Name 5 things you see (e.g., mug, tree)"),
            ("4 Things You Feel", 4, "Notice 4 physical sensations (e.g., chair, shirt)"),
            ("3 Things You Hear", 3, "Listen for 3 sounds (e.g., birds, typing)"),
            ("2 Things You Smell", 2, "Identify 2 smells or recall favorite scents"),
            ("1 Thing You Taste", 1, "Notice a taste or sip water to describe it")
        ]
        self.current_step = 0
        self.responses = []
        self.total_steps = len(self.steps)

    def get_current_step(self):
        """Return the current step's title, count, and prompt."""
        if self.current_step < self.total_steps:
            return self.steps[self.current_step]
        return None

    def record_response(self, response):
        """Record the user's response for the current step."""
        self.responses.append(response)

    def next_step(self):
        """Move to the next step."""
        self.current_step += 1
        return self.get_current_step()

    def get_progress(self):
        """Return the progress as a percentage."""
        return (self.current_step / self.total_steps) * 100

    def is_complete(self):
        """Check if the exercise is complete."""
        return self.current_step >= self.total_steps

    def reset(self):
        """Reset the exercise."""
        self.current_step = 0
        self.responses = []

    def start_timer(self, duration=120):
        """Run a timer for the given duration (in seconds). Returns True when done."""
        for remaining in range(duration, -1, -1):
            minutes = remaining // 60
            seconds = remaining % 60
            yield f"Time left: {minutes}:{seconds:02d}"
            time.sleep(1)
        yield "Time's up! Feel grounded?"
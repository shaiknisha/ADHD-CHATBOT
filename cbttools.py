import json
import time
from datetime import datetime
import threading
import os

class CBTTools:
    def __init__(self):
        self.sounds_playing = False
        self.behavioral_streak = 0
        self.behavioral_timer_thread = None
        self.exposure_timer_thread = None
        self.behavioral_timer_running = False
        self.exposure_timer_running = False
        self._load_streak()

    def _load_streak(self):
        """Load the behavioral streak from file."""
        try:
            if os.path.exists("assets/behavioral_streak.json"):
                with open("assets/behavioral_streak.json", "r") as f:
                    data = json.load(f)
                    self.behavioral_streak = data.get("streak", 0)
        except Exception as e:
            print(f"Error loading streak: {str(e)}")

    def _save_streak(self):
        """Save the behavioral streak to file."""
        try:
            with open("assets/behavioral_streak.json", "w") as f:
                json.dump({"streak": self.behavioral_streak}, f)
        except Exception as e:
            print(f"Error saving streak: {str(e)}")

    def save_thought_record(self, thought, evidence_for, evidence_against, balanced_thought):
        """Save a thought record to file and return a success message."""
        if not thought or not balanced_thought:
            return False, "Please enter at least a negative thought and a balanced thought."

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            record = f"[{timestamp}]\nThought: {thought}\nEvidence For: {evidence_for}\nEvidence Against: {evidence_against}\nBalanced Thought: {balanced_thought}\n---\n"
            with open("assets/thought_records.txt", "a") as f:
                f.write(record)
            return True, "Thought record saved successfully! You're making great progress in reframing your thoughts."
        except Exception as e:
            return False, f"Error saving thought record: {str(e)}"

    def get_thought_records(self):
        """Retrieve all thought records from file."""
        try:
            if not os.path.exists("assets/thought_records.txt"):
                return []
            with open("assets/thought_records.txt", "r") as f:
                content = f.read().strip()
                if not content:
                    return []
                return content.split("---\n")[:-1]  # Split by separator, ignore last empty entry
        except Exception as e:
            return [f"Error loading thought records: {str(e)}"]

    def clear_thought_records(self):
        """Clear all thought records from file."""
        try:
            with open("assets/thought_records.txt", "w") as f:
                f.write("")
            return True, "Thought records cleared successfully."
        except Exception as e:
            return False, f"Error clearing thought records: {str(e)}"

    def start_behavioral_task(self, task, reward, duration, callback, update_timer_callback, streak_callback):
        """Start a timer for a behavioral activation task."""
        if not task or not reward:
            return False, "Please enter both a starter task and a reward."

        if self.behavioral_timer_thread and self.behavioral_timer_thread.is_alive():
            return False, "Behavioral task timer is already running!"

        self.behavioral_timer_running = True
        def run_timer():
            total_seconds = duration * 60
            while total_seconds > 0 and self.behavioral_timer_running:
                mins, secs = divmod(total_seconds, 60)
                update_timer_callback(f"Time left: {mins:02d}:{secs:02d}")
                time.sleep(1)
                total_seconds -= 1
            if self.behavioral_timer_running:
                update_timer_callback("")
                self.behavioral_streak += 1
                self._save_streak()
                streak_callback(self.behavioral_streak)
                callback("Behavioral Activation", f"Task complete! Enjoy your reward: {reward}")
            else:
                update_timer_callback("Timer stopped.")

        self.behavioral_timer_thread = threading.Thread(target=run_timer)
        self.behavioral_timer_thread.start()
        return True, f"Starting {duration}-minute task: {task}. Reward: {reward}"

    def stop_behavioral_task(self):
        """Stop the behavioral activation timer."""
        if self.behavioral_timer_thread and self.behavioral_timer_thread.is_alive():
            self.behavioral_timer_running = False
            self.behavioral_timer_thread.join()
            return True, "Behavioral task timer stopped."
        return False, "No behavioral task timer is running."

    def toggle_background_sounds(self):
        """Toggle simulated background sounds and return the new state and message."""
        self.sounds_playing = not self.sounds_playing
        if self.sounds_playing:
            return True, "Playing focus-boosting background sounds... (Simulated)", "Stop Background Sounds"
        return False, "Background sounds stopped.", "Play Background Sounds"

    def save_stimulus_control_state(self, checklist):
        """Save the stimulus control checklist state to file."""
        try:
            with open("assets/stimulus_control.json", "w") as f:
                json.dump(checklist, f)
        except Exception as e:
            print(f"Error saving stimulus control state: {str(e)}")

    def load_stimulus_control_state(self):
        """Load the stimulus control checklist state from file."""
        try:
            if not os.path.exists("assets/stimulus_control.json"):
                return {
                    "Clean desk": False,
                    "Noise-canceling headphones": False,
                    "Turn off notifications": False
                }
            with open("assets/stimulus_control.json", "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading stimulus control state: {str(e)}")
            return {
                "Clean desk": False,
                "Noise-canceling headphones": False,
                "Turn off notifications": False
            }

    def save_problem_solving(self, problem, solutions, chosen_solution):
        """Save a problem-solving worksheet to file and return a success message."""
        if not problem or not solutions or not chosen_solution:
            return False, "Please fill out all fields in the problem-solving worksheet."

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            record = f"[{timestamp}]\nProblem: {problem}\nSolutions: {solutions}\nChosen Solution: {chosen_solution}\n---\n"
            with open("assets/problem_solving.txt", "a") as f:
                f.write(record)
            return True, "Problem-solving worksheet saved successfully! Great job tackling that problem."
        except Exception as e:
            return False, f"Error saving problem-solving worksheet: {str(e)}"

    def get_problem_solving_worksheets(self):
        """Retrieve all problem-solving worksheets from file."""
        try:
            if not os.path.exists("assets/problem_solving.txt"):
                return []
            with open("assets/problem_solving.txt", "r") as f:
                content = f.read().strip()
                if not content:
                    return []
                return content.split("---\n")[:-1]  # Split by separator, ignore last empty entry
        except Exception as e:
            return [f"Error loading problem-solving worksheets: {str(e)}"]

    def clear_problem_solving_worksheets(self):
        """Clear all problem-solving worksheets from file."""
        try:
            with open("assets/problem_solving.txt", "w") as f:
                f.write("")
            return True, "Problem-solving worksheets cleared successfully."
        except Exception as e:
            return False, f"Error clearing problem-solving worksheets: {str(e)}"

    def start_exposure_task(self, task, duration, callback, update_timer_callback, update_progress_callback):
        """Start an exposure therapy task, log it, and return a success message."""
        try:
            duration = int(duration)
            if duration <= 0:
                raise ValueError("Duration must be positive.")
        except ValueError:
            return False, "Please enter a valid duration in minutes (e.g., 2)."

        if not task:
            return False, "Please enter an exposure task."

        if self.exposure_timer_thread and self.exposure_timer_thread.is_alive():
            return False, "Exposure task timer is already running!"

        self.exposure_timer_running = True
        def run_timer():
            total_seconds = duration * 60
            initial_seconds = total_seconds
            while total_seconds > 0 and self.exposure_timer_running:
                mins, secs = divmod(total_seconds, 60)
                update_timer_callback(f"Time left: {mins:02d}:{secs:02d}")
                progress = 1 - (total_seconds / initial_seconds)
                update_progress_callback(progress)
                time.sleep(1)
                total_seconds -= 1
            if self.exposure_timer_running:
                update_timer_callback("")
                update_progress_callback(1.0)
                callback("Exposure Therapy", f"Exposure task complete! Great job facing your fear: {task}")

                # Log the exposure session
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                log_entry = f"[{timestamp}] Task: {task}, Duration: {duration} minutes\n"
                with open("assets/exposure_log.txt", "a") as f:
                    f.write(log_entry)
            else:
                update_timer_callback("Timer stopped.")
                update_progress_callback(0)

        self.exposure_timer_thread = threading.Thread(target=run_timer)
        self.exposure_timer_thread.start()
        return True, f"Starting exposure task: {task} for {duration} minutes."

    def stop_exposure_task(self):
        """Stop the exposure therapy timer."""
        if self.exposure_timer_thread and self.exposure_timer_thread.is_alive():
            self.exposure_timer_running = False
            self.exposure_timer_thread.join()
            return True, "Exposure task timer stopped."
        return False, "No exposure task timer is running."

    def get_exposure_message(self):
        """Return an encouragement message based on the number of exposure sessions."""
        try:
            if not os.path.exists("assets/exposure_log.txt"):
                return "Start your first exposure session!"
            with open("assets/exposure_log.txt", "r") as f:
                sessions = len(f.readlines())
            if sessions == 0:
                return "Start your first exposure session!"
            elif sessions < 5:
                return f"You've completed {sessions} session(s). Keep going!"
            elif sessions < 10:
                return f"Wow, {sessions} sessions! You're making great progress."
            else:
                return f"Incredible! {sessions} sessions completed. You're a pro!"
        except Exception as e:
            return f"Error updating exposure message: {str(e)}"
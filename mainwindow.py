import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
os.chdir(parent_dir)
print(f"Working directory set to: {os.getcwd()}")
import customtkinter as ctk
from datetime import datetime, timedelta
import threading
import uuid
import random
import schedule
import re
import time
import json
from backend.speechutils import speak_text, recognize_speech
from backend.reminderhandler import add_task, get_tasks, complete_task, delete_tasks
from backend.mindfulness import MindfulnessExercise
from backend.cbttools import CBTTools
import matplotlib.pyplot as plt
import numpy as np

class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ADHD Assistant")
        self.geometry("1400x800")
        self.appearance_mode = "dark"
        ctk.set_appearance_mode(self.appearance_mode)
        self.streak = 0
        self.rewards = []
        self.load_gamification_data()
        self.focus_mode = False
        self.sidebar_collapsed = False
        self.tools_collapsed = False
        self.mindfulness_exercise = MindfulnessExercise()
        self.cbt_tools = CBTTools()
        self.timer_thread = None
        self.chat_sessions = {}
        self.current_chat = None
        self.pomodoro_running = False
        self.pomodoro_phase = "Work"
        self.pomodoro_count = 0
        self.is_recording = False
        self.notification_popup = None
        self.cbt_window = None
        self.focus_window = None
        self.chat_history_visible = False
        self.productivity_log = []
        self.pending_task_progress = 0
        self.focus_window_open = False
        self.main_container = ctk.CTkFrame(self, fg_color="#171718")
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_columnconfigure(1, weight=1)
        self.sidebar_toggle_btn = ctk.CTkButton(
            self.main_container,
            text="🗂️ Collapse Sidebar",
            command=self.toggle_sidebar,
            font=("Times New Roman", 14),
            width=150,
            fg_color="black",
            hover_color="#777777"
        )
        self.sidebar_toggle_btn.grid(row=0, column=0, sticky="nw", padx=(5, 10), pady=(5, 5))
        self.tools_toggle_btn = ctk.CTkButton(
            self.main_container,
            text="🛠️ Collapse Tools",
            command=self.toggle_tools,
            font=("Times New Roman", 14),
            width=150,
            fg_color="black",
            hover_color="#777777"
        )
        self.tools_toggle_btn.grid(row=0, column=2, sticky="ne", padx=(10, 5), pady=(5, 5))
        self.sidebar_frame = ctk.CTkFrame(self.main_container, width=300, fg_color="#262627")
        self.sidebar_frame.grid(row=1, column=0, sticky="ns", padx=(5, 10))
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color="#262627")
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=5)
        self.tools_frame = ctk.CTkFrame(self.main_container, width=300, fg_color="#2A2A2A")
        self.tools_frame.grid(row=1, column=2, sticky="ns", padx=(10, 5))
        self.build_sidebar()
        self.build_content_area()
        self.build_tools_area()
        self.create_new_chat()
        self.update_reminders_list()
        os.makedirs("assets", exist_ok=True)
        for file_path, content in [
            ("assets/tasks.json", "[]"),
            ("assets/affirmation.txt", "\n".join([
                "You are capable of amazing things!",
                "Believe in yourself, and you’ll be unstoppable.",
                "Every small step forward is a victory.",
                "You’ve got this—keep going!",
                "Challenges are just opportunities in disguise.",
                "Your potential is limitless—don’t hold back!",
                "Today is a new day to shine.",
                "You are stronger than you think.",
                "Progress, not perfection—keep moving forward!",
                "You’re doing great—give yourself some credit!"
            ]) + "\n"),
            ("assets/thought_records.txt", ""),
            ("assets/problem_solving.txt", ""),
            ("assets/exposure_log.txt", ""),
            ("assets/stimulus_control.json", '{"Clean desk": false, "Noise-canceling headphones": false, "Turn off notifications": false}'),
            ("assets/gamification.json", '{"streak": 0, "rewards": []}')
        ]:
            if not os.path.exists(file_path):
                with open(file_path, "w") as f:
                    f.write(content)

    def load_gamification_data(self):
        try:
            with open("assets/gamification.json", "r") as f:
                data = json.load(f)
                self.streak = data.get("streak", 0)
                self.rewards = data.get("rewards", [])
        except:
            self.streak = 0
            self.rewards = []

    def save_gamification_data(self):
        with open("assets/gamification.json", "w") as f:
            json.dump({"streak": self.streak, "rewards": self.rewards}, f)

    def build_sidebar(self):
        self.header_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="ADHD Assistant",
            font=("Times New Roman", 24, "bold"),
            text_color="white"
        )
        self.header_label.pack(pady=(15, 10))
        self.chat_controls_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.chat_controls_frame.pack(pady=5, padx=10, fill="x")
        self.new_chat_btn = ctk.CTkButton(
            self.chat_controls_frame,
            text="✏️ New Chat",
            command=self.create_new_chat,
            font=("Times New Roman", 14),
            width=80,
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.new_chat_btn.pack(side="left", padx=3)
        self.upload_chat_btn = ctk.CTkButton(
            self.chat_controls_frame,
            text="⤴️ Upload",
            command=self.upload_chat,
            font=("Times New Roman", 14),
            width=80,
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.upload_chat_btn.pack(side="left", padx=3)
        self.chat_history_toggle_btn = ctk.CTkButton(
            self.chat_controls_frame,
            text="🗂️ History",
            command=self.toggle_chat_history,
            font=("Times New Roman", 14),
            width=80,
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.chat_history_toggle_btn.pack(side="left", padx=3)
        self.chat_history_frame = ctk.CTkFrame(self.sidebar_frame)
        self.chat_history_frame.pack_forget()
        self.cbt_tools_btn = ctk.CTkButton(
            self.sidebar_frame,
            text="🧠 CBT Tools",
            command=self.open_cbt_tools,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.cbt_tools_btn.pack(pady=10, padx=10, fill="x")
        self.focus_tools_btn = ctk.CTkButton(
            self.sidebar_frame,
            text="🎯 Focus Tools",
            command=self.open_focus_tools,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.focus_tools_btn.pack(pady=10, padx=10, fill="x")
        self.focus_mode_switch = ctk.CTkSwitch(
            self.sidebar_frame,
            text="🎯 Focus Mode",
            command=self.toggle_focus_mode,
            font=("Times New Roman", 14),
            text_color="white",
            fg_color="#555555",
            progress_color="#a2a2d0"
        )
        self.focus_mode_switch.pack(pady=10, padx=10, anchor="w")
        self.theme_toggle = ctk.CTkSwitch(
            self.sidebar_frame,
            text="🌙 Dark Mode",
            command=self.toggle_theme,
            font=("Times New Roman", 14),
            text_color="white",
            fg_color="#555555",
            progress_color="#a2a2d0"
        )
        self.theme_toggle.pack(pady=10, padx=10, anchor="w")
        if self.appearance_mode == "dark":
            self.theme_toggle.select()

    def toggle_sidebar(self):
        if self.sidebar_collapsed:
            self.sidebar_frame.grid(row=1, column=0, sticky="ns", padx=(5, 10))
            self.sidebar_toggle_btn.configure(text="🗂️ Collapse Sidebar")
            self.sidebar_collapsed = False
        else:
            self.sidebar_frame.grid_forget()
            self.sidebar_toggle_btn.configure(text="🗂️ Expand Sidebar")
            self.sidebar_collapsed = True

    def toggle_tools(self):
        if self.tools_collapsed:
            self.tools_frame.grid(row=1, column=2, sticky="ns", padx=(10, 5))
            self.tools_toggle_btn.configure(text="🛠️ Collapse Tools")
            self.tools_collapsed = False
        else:
            self.tools_frame.grid_forget()
            self.tools_toggle_btn.configure(text="🛠️ Expand Tools")
            self.tools_collapsed = True

    def toggle_focus_mode(self):
        self.focus_mode = not self.focus_mode
        if self.focus_mode:
            self.sidebar_frame.grid_forget()
            self.tools_frame.grid_forget()
            self.sidebar_toggle_btn.grid_forget()
            self.tools_toggle_btn.grid_forget()
            self.focus_mode_off_btn.pack(side="top", anchor="ne", padx=10, pady=5)
            self.add_message("Bot", "Focus Mode enabled. Non-essential elements hidden.")
        else:
            if not self.sidebar_collapsed:
                self.sidebar_frame.grid(row=1, column=0, sticky="ns", padx=(5, 10))
            if not self.tools_collapsed:
                self.tools_frame.grid(row=1, column=2, sticky="ns", padx=(10, 5))
            self.sidebar_toggle_btn.grid(row=0, column=0, sticky="nw", padx=(5, 10), pady=(5, 5))
            self.tools_toggle_btn.grid(row=0, column=2, sticky="ne", padx=(10, 5), pady=(5, 5))
            self.focus_mode_off_btn.pack_forget()
            self.add_message("Bot", "Focus Mode disabled.")

    def build_content_area(self):
        self.focus_mode_off_btn = ctk.CTkButton(
            self.content_frame,
            text="🎯 Turn Off Focus Mode",
            command=self.toggle_focus_mode,
            font=("Times New Roman", 14),
            width=150,
            fg_color="#FF4500",
            hover_color="#FF6347"
        )
        self.focus_mode_off_btn.pack_forget()
        quick_log_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        quick_log_frame.pack(fill="x", padx=10, pady=5)
        quick_log_btn = ctk.CTkButton(
            quick_log_frame,
            text="📝 Quick Log",
            command=self.quick_log,
            font=("Times New Roman", 14),
            width=100,
            fg_color="black",
            hover_color="#777777"
        )
        quick_log_btn.pack(side="left")
        self.chat_display = ctk.CTkTextbox(
            self.content_frame,
            font=("Times New Roman", 14),
            wrap="word",
            fg_color="#262627",
            text_color="white",
            border_spacing=10
        )
        self.chat_display.pack(fill="both", expand=True, padx=10, pady=5)
        self.chat_display.configure(state="disabled")
        self.input_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.input_frame.pack(fill="x", padx=10, pady=5)
        self.user_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Type your message here...",
            font=("Times New Roman", 14),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.user_input.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.user_input.bind("<Return>", lambda event: self.send_message())
        self.mic_btn = ctk.CTkButton(
            self.input_frame,
            text="🎤 Voice",
            width=80,
            command=self.toggle_recording,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        self.mic_btn.pack(side="left", padx=(0, 5))
        self.speaker_btn = ctk.CTkButton(
            self.input_frame,
            text="🔊 Speak",
            width=80,
            command=self.speak_last_response,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        self.speaker_btn.pack(side="left", padx=(0, 5))
        send_btn = ctk.CTkButton(
            self.input_frame,
            text="📤 Send",
            command=self.send_message,
            font=("Times New Roman", 14),
            width=80,
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        send_btn.pack(side="right")

    def quick_log(self):
        thought = self.user_input.get().strip()
        if thought:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open("assets/thought_records.txt", "a") as f:
                f.write(f"Quick Log [{timestamp}]: {thought}\n")
            self.add_message("Bot", f"Logged thought: {thought}")
            self.user_input.delete(0, "end")
        else:
            self.add_message("Bot", "Please enter a thought to log.")

    def build_tools_area(self):
        self.tools_tabs = ctk.CTkTabview(
            self.tools_frame,
            fg_color="#232222",
            segmented_button_fg_color="#555555",
            segmented_button_selected_color="#a2a2d0",
            segmented_button_selected_hover_color="#4682B4",
            text_color="white"
        )
        self.tools_tabs.pack(fill="both", expand=True, padx=5, pady=5)
        self.tools_tabs.add("Reminders")
        self.tools_tabs.add("Pomodoro")
        self.tools_tabs.add("Affirmations")
        reminders_frame = self.tools_tabs.tab("Reminders")
        reminder_input_frame = ctk.CTkFrame(reminders_frame, fg_color="transparent")
        reminder_input_frame.pack(fill="x", padx=5, pady=5)
        self.reminder_input = ctk.CTkEntry(
            reminder_input_frame,
            placeholder_text="New task...",
            font=("Times New Roman", 14),
            fg_color="#555555",
            text_color="white",
            border_color="#777777"
        )
        self.reminder_input.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.time_input = ctk.CTkEntry(
            reminder_input_frame,
            placeholder_text="HH:MM AM/PM",
            width=100,
            font=("Times New Roman", 14),
            fg_color="#555555",
            text_color="white",
            border_color="#777777"
        )
        self.time_input.pack(side="left", padx=(0, 5))
        self.priority_input = ctk.CTkOptionMenu(
            reminder_input_frame,
            values=["Low", "Medium", "High"],
            width=80,
            font=("Times New Roman", 12),
            fg_color="#555555",
            button_color="#555555",
            button_hover_color="#777777",
            text_color="white",
            dropdown_fg_color="#555555",
            dropdown_text_color="white"
        )
        self.priority_input.pack(side="left", padx=(0, 5))
        add_reminder_btn = ctk.CTkButton(
            reminder_input_frame,
            text="➕ Add",
            width=50,
            command=self.add_reminder,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        add_reminder_btn.pack(side="right")
        self.reminders_list_frame = ctk.CTkScrollableFrame(reminders_frame, fg_color="transparent", width=250)  # Increased width
        self.reminders_list_frame.pack(fill="both", expand=True, padx=5, pady=5)
        pomodoro_frame = self.tools_tabs.tab("Pomodoro")
        self.pomodoro_display = ctk.CTkLabel(
            pomodoro_frame,
            text="25:00",
            font=("Times New Roman", 48, "bold"),
            text_color="white"
        )
        self.pomodoro_display.pack(pady=10)
        self.pomodoro_status = ctk.CTkLabel(
            pomodoro_frame,
            text="Ready to start",
            font=("Times New Roman", 16),
            text_color="white"
        )
        self.pomodoro_status.pack(pady=5)
        pomodoro_controls = ctk.CTkFrame(pomodoro_frame, fg_color="transparent")
        pomodoro_controls.pack(fill="x", padx=5, pady=5)
        self.pomodoro_start_btn = ctk.CTkButton(
            pomodoro_controls,
            text="▶ Start",
            command=self.toggle_pomodoro,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        self.pomodoro_start_btn.pack(side="left", fill="x", expand=True, padx=3)
        self.pomodoro_reset_btn = ctk.CTkButton(
            pomodoro_controls,
            text="🔄 Reset",
            command=self.reset_pomodoro,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        self.pomodoro_reset_btn.pack(side="right", fill="x", expand=True, padx=3)
        affirmations_frame = self.tools_tabs.tab("Affirmations")
        affirmation_label = ctk.CTkLabel(
            affirmations_frame,
            text="💡 Daily Affirmations",
            font=("Times New Roman", 18, "bold"),
            text_color="white"
        )
        affirmation_label.pack(pady=10)
        self.tools_affirmation_display = ctk.CTkLabel(
            affirmations_frame,
            text="Click below to get an affirmation!",
            font=("Times New Roman", 14),
            wraplength=250,
            text_color="white"
        )
        self.tools_affirmation_display.pack(pady=5)
        ctk.CTkButton(
            affirmations_frame,
            text="✨ Show Affirmation",
            command=self.show_next_affirmation_tools,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#777777"
        ).pack(pady=10)

    def open_focus_tools(self):
        if self.focus_window is not None and self.focus_window.winfo_exists():
            self.focus_window.focus()
            return
        self.focus_window = ctk.CTkToplevel(self)
        self.focus_window.title("Focus Tools")
        self.focus_window.configure(fg_color="#1C2526")
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = screen_width // 2
        window_height = screen_height // 2
        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2
        self.focus_window.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.focus_window_open = True
        self.focus_window.protocol("WM_DELETE_WINDOW", self.on_focus_window_close)
        focus_tabs = ctk.CTkTabview(
            self.focus_window,
            fg_color="#232222",
            segmented_button_fg_color="#555555",
            segmented_button_selected_color="#a2a2d0",
            segmented_button_selected_hover_color="#4682B4",
            text_color="white"
        )
        focus_tabs.pack(fill="both", expand=True, padx=5, pady=5)
        focus_tabs.add("Affirmations")
        focus_tabs.add("Mindfulness")
        focus_tabs.add("Templates")
        focus_tabs.add("Progress")
        affirmations_frame = focus_tabs.tab("Affirmations")
        affirmation_label = ctk.CTkLabel(
            affirmations_frame,
            text="Get an Uplifting Affirmation!",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        affirmation_label.pack(pady=10)
        self.affirmation_display = ctk.CTkButton(
            affirmations_frame,
            text="Click to Start",
            command=self.show_next_affirmation,
            font=("Times New Roman", 16),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.affirmation_display.pack(pady=5)
        mindfulness_frame = focus_tabs.tab("Mindfulness")
        mindfulness_label = ctk.CTkLabel(
            mindfulness_frame,
            text="🧘 5-4-3-2-1 Mindfulness",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        mindfulness_label.pack(pady=5)
        self.mindfulness_progress = ctk.CTkProgressBar(
            mindfulness_frame,
            width=200,
            fg_color="#555555",
            progress_color="#a2a2d0"
        )
        self.mindfulness_progress.pack(pady=5)
        self.mindfulness_progress.set(0)
        self.mindfulness_step_label = ctk.CTkLabel(
            mindfulness_frame,
            text="",
            font=("Times New Roman", 18, "bold"),
            text_color="white"
        )
        self.mindfulness_step_label.pack(pady=5)
        self.mindfulness_prompt_label = ctk.CTkLabel(
            mindfulness_frame,
            text="",
            font=("Times New Roman", 14),
            wraplength=300,
            text_color="white"
        )
        self.mindfulness_prompt_label.pack(pady=5)
        self.mindfulness_response_entry = ctk.CTkEntry(
            mindfulness_frame,
            placeholder_text="Type what you notice (optional)",
            width=200,
            font=("Times New Roman", 14),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.mindfulness_response_entry.pack(pady=5)
        mindfulness_buttons_frame = ctk.CTkFrame(mindfulness_frame, fg_color="transparent")
        mindfulness_buttons_frame.pack(pady=5)
        self.mindfulness_next_btn = ctk.CTkButton(
            mindfulness_buttons_frame,
            text="➡️ Next",
            command=self.mindfulness_next_step,
            width=80,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        )
        self.mindfulness_next_btn.pack(side="left", padx=3)
        ctk.CTkButton(
            mindfulness_buttons_frame,
            text="⏱️ Start Timer",
            command=self.mindfulness_start_timer,
            width=80,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            mindfulness_buttons_frame,
            text="⏰ Set Reminder",
            command=self.mindfulness_set_reminder,
            width=80,
            font=("Times New Roman", 14),
            fg_color="#a2a2d0",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        self.mindfulness_timer_label = ctk.CTkLabel(
            mindfulness_frame,
            text="",
            font=("Times New Roman", 14),
            text_color="white"
        )
        self.mindfulness_timer_label.pack(pady=5)
        self.mindfulness_start_exercise()
        templates_frame = focus_tabs.tab("Templates")
        templates_label = ctk.CTkLabel(
            templates_frame,
            text="📋 Quick-Start Templates",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        templates_label.pack(pady=10)
        templates = {
            "Morning Routine": "1. Wake up at 7:00 AM\n2. Drink water\n3. 5-min stretch\n4. Plan your day",
            "Work Block": "1. Set up workspace\n2. Pomodoro: 25 min work, 5 min break\n3. Review progress",
            "Evening Wind-Down": "1. No screens 1 hr before bed\n2. Journal thoughts\n3. Mindfulness exercise"
        }
        for name, tasks in templates.items():
            btn = ctk.CTkButton(
                templates_frame,
                text=f"📋 {name}",
                command=lambda t=tasks: self.apply_template(t),
                font=("Times New Roman", 16),
                fg_color="#a2a2d0",
                hover_color="#4682B4"
            )
            btn.pack(pady=5, padx=10, fill="x")
        progress_frame = focus_tabs.tab("Progress")
        progress_label = ctk.CTkLabel(
            progress_frame,
            text="📊 Task Progress",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        progress_label.pack(pady=10)
        self.task_progress_bar = ctk.CTkProgressBar(
            progress_frame,
            width=200,
            fg_color="#555555",
            progress_color="#a2a2d0"
        )
        self.task_progress_bar.pack(pady=5)
        self.task_progress_bar.set(self.pending_task_progress)
        self.streak_label = ctk.CTkLabel(
            progress_frame,
            text=f"🔥 Streak: {self.streak} days",
            font=("Times New Roman", 16),
            text_color="white"
        )
        self.streak_label.pack(pady=5)
        self.rewards_label = ctk.CTkLabel(
            progress_frame,
            text=f"🏆 Rewards: {', '.join(self.rewards) if self.rewards else 'None yet'}",
            font=("Times New Roman", 16),
            text_color="white"
        )
        self.rewards_label.pack(pady=5)
        visualize_btn = ctk.CTkButton(
            progress_frame,
            text="📈 Visualize Productivity",
            command=self.visualize_productivity,
            font=("Times New Roman", 16),
            fg_color="#a2a2d0",
            hover_color="#777777"
        )
        visualize_btn.pack(pady=5)

    def on_focus_window_close(self):
        self.focus_window_open = False
        self.focus_window.destroy()
        self.focus_window = None

    def apply_template(self, tasks):
        for task in tasks.split("\n"):
            if task.strip():
                add_task(task.strip(), "Not set", callback=self.safe_display_notification)
        self.update_reminders_list()
        self.add_message("Bot", f"Applied template with tasks:\n{tasks}")

    def show_next_affirmation(self):
        with open("assets/affirmation.txt", "r") as f:
            affirmations = [line.strip() for line in f if line.strip()]
        if affirmations:
            affirmation = random.choice(affirmations)
            if hasattr(self, 'affirmation_display') and self.focus_window_open and self.affirmation_display.winfo_exists():
                self.affirmation_display.configure(text=affirmation)
            self.add_message("Bot", f"Affirmation: {affirmation}")
            threading.Thread(target=lambda: speak_text(affirmation), daemon=True).start()
            return affirmation
        return None

    def show_next_affirmation_tools(self):
        with open("assets/affirmation.txt", "r") as f:
            affirmations = [line.strip() for line in f if line.strip()]
        if affirmations:
            affirmation = random.choice(affirmations)
            self.tools_affirmation_display.configure(text=affirmation)
            self.add_message("Bot", f"Affirmation: {affirmation}")
            threading.Thread(target=lambda: speak_text(affirmation), daemon=True).start()
            return affirmation
        return None

    def get_random_affirmation(self):
        with open("assets/affirmation.txt", "r") as f:
            affirmations = [line.strip() for line in f if line.strip()]
        return random.choice(affirmations) if affirmations else "Keep up the great work!"

    def add_reminder(self):
        task_text = self.reminder_input.get().strip()
        time_str = self.time_input.get().strip()
        priority = self.priority_input.get()

        if not task_text:
            self.add_message("Bot", "Please enter a task for the reminder.")
            return

        time_24h = self.validate_time_format(time_str) if time_str else "Not set"
        if time_str and not time_24h:
            self.add_message("Bot", "Invalid time format. Please use HH:MM AM/PM (e.g., 02:30 PM).")
            return

        try:
            task = add_task(task_text, time_24h, priority=priority, callback=self.safe_display_notification)
            self.reminder_input.delete(0, "end")
            self.time_input.delete(0, "end")
            self.priority_input.set("Low")
            self.update_reminders_list()  # Ensure the list is updated
            self.add_message("Bot", f"Reminder added: {task_text} (Due: {self.convert_to_12hour(time_24h)}, Priority: {priority})")
        except Exception as e:
            self.add_message("Bot", f"Error adding reminder: {str(e)}")

    def update_reminders_list(self):
        # Clear existing widgets
        for widget in self.reminders_list_frame.winfo_children():
            widget.destroy()

        tasks = get_tasks()
        pending_tasks = [task for task in tasks if task.get("status") != "completed"]

        if not pending_tasks:
            # Display a message if there are no tasks
            no_tasks_label = ctk.CTkLabel(
                self.reminders_list_frame,
                text="No pending tasks. Add a new task to get started!",
                font=("Times New Roman", 12),
                text_color="white"
            )
            no_tasks_label.pack(fill="x", padx=5, pady=5)
            print("No pending tasks to display.")
            self.update_task_progress()
            return

        for idx, task in enumerate(pending_tasks):
            task_frame = ctk.CTkFrame(self.reminders_list_frame, fg_color="transparent")
            task_frame.pack(fill="x", padx=5, pady=3)
            due_time = self.convert_to_12hour(task.get("due_time", "Not set"))
            priority = task.get("priority", "Low")
            color = {"Low": "green", "Medium": "orange", "High": "red"}[priority]
            task_label = ctk.CTkLabel(
                task_frame,
                text=f"📌 {task['task']} (Due: {due_time}, Priority: {priority})",
                anchor="w",
                font=("Times New Roman", 12),
                text_color=color,
                wraplength=150  # Ensure text wraps to avoid overflow
            )
            task_label.pack(side="left", fill="x", expand=True, padx=5)
            delete_btn = ctk.CTkButton(
                task_frame,
                text="🗑️",
                width=30,
                command=lambda id=task["id"]: self.delete_task(id),
                font=("Times New Roman", 12),
                fg_color="#FF4500",
                hover_color="#FF6347"
            )
            delete_btn.pack(side="right", padx=2)
            print(f"Added delete button for task: {task['task']} (ID: {task['id']})")  # Debug log
            complete_btn = ctk.CTkButton(
                task_frame,
                text="✅",
                width=30,
                command=lambda id=task["id"]: self.complete_reminder(id),
                font=("Times New Roman", 12),
                fg_color="#1E90FF",
                hover_color="#4682B4"
            )
            complete_btn.pack(side="right", padx=2)
        self.reminders_list_frame.update()  # Force UI refresh
        print(f"Updated reminders list with {len(pending_tasks)} tasks.")
        self.update_task_progress()

    def delete_task(self, task_id):
        delete_tasks([task_id])
        self.update_reminders_list()  # Ensure the list is updated after deletion
        self.add_message("Bot", f"Task with ID {task_id} has been deleted.")

    def complete_reminder(self, task_id):
        complete_task(task_id)
        self.streak += 1
        self.productivity_log.append(datetime.now().strftime("%Y-%m-%d"))
        if self.streak % 5 == 0:
            new_reward = f"Badge-{self.streak}"
            self.rewards.append(new_reward)
            self.add_message("Bot", f"🎉 Congratulations! You've earned a new reward: {new_reward}")
        self.save_gamification_data()
        if self.focus_window_open and hasattr(self, 'streak_label') and self.streak_label.winfo_exists():
            self.streak_label.configure(text=f"🔥 Streak: {self.streak} days")
        if self.focus_window_open and hasattr(self, 'rewards_label') and self.rewards_label.winfo_exists():
            self.rewards_label.configure(text=f"🏆 Rewards: {', '.join(self.rewards) if self.rewards else 'None yet'}")
        self.update_reminders_list()  # Ensure the list is updated
        self.show_next_affirmation()

    def update_task_progress(self):
        tasks = get_tasks()
        total = len(tasks)
        completed = sum(1 for task in tasks if task.get("status") == "completed")
        progress = completed / total if total > 0 else 0
        self.pending_task_progress = progress
        if self.focus_window_open and hasattr(self, 'task_progress_bar') and self.task_progress_bar.winfo_exists():
            self.task_progress_bar.set(progress)

    def visualize_productivity(self):
        dates = [datetime.strptime(d, "%Y-%m-%d").date() for d in self.productivity_log]
        if not dates:
            self.add_message("Bot", "No productivity data to visualize yet.")
            return
        date_counts = {}
        for d in dates:
            date_counts[d] = date_counts.get(d, 0) + 1
        plt.figure(figsize=(10, 5))
        plt.bar(list(date_counts.keys()), list(date_counts.values()), color="skyblue")
        plt.title("Productivity Over Time")
        plt.xlabel("Date")
        plt.ylabel("Tasks Completed")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("assets/productivity_chart.png")
        plt.close()
        self.add_message("Bot", "Productivity chart saved to assets/productivity_chart.png")

    def toggle_recording(self):
        if not self.is_recording:
            self.is_recording = True
            self.mic_btn.configure(text="⏹ Stop")
            self.user_input.configure(state="disabled")
            threading.Thread(target=self.record_speech, daemon=True).start()
        else:
            self.is_recording = False
            self.mic_btn.configure(text="🎤 Voice")
            self.user_input.configure(state="normal")

    def record_speech(self):
        try:
            self.user_input.delete(0, "end")
            self.user_input.insert(0, "Listening...")
            text = recognize_speech(timeout=10, phrase_time_limit=15)
            self.user_input.delete(0, "end")
            self.user_input.insert(0, text)
            self.user_input.configure(state="normal")
            if text.lower().startswith("set reminder"):
                parts = text.split(" to ")
                if len(parts) > 1:
                    task = parts[0].replace("set reminder", "").strip()
                    time_str = parts[1].strip()
                    self.reminder_input.delete(0, "end")
                    self.reminder_input.insert(0, task)
                    self.time_input.delete(0, "end")
                    self.time_input.insert(0, time_str)
                    self.add_reminder()
            elif text and not text.startswith("Sorry,"):
                self.send_message()
            else:
                self.add_message("Bot", text)
            self.toggle_recording()
        except Exception as e:
            self.add_message("Bot", f"Error during speech recognition: {str(e)}")
            self.user_input.configure(state="normal")
            self.toggle_recording()

    def sync_data(self):
        self.add_message("Bot", "Syncing data with cloud... (Simulated)")
        time.sleep(1)
        self.add_message("Bot", "Data synced successfully!")

    def toggle_chat_history(self):
        if self.chat_history_visible:
            self.chat_history_frame.pack_forget()
            self.chat_history_visible = False
        else:
            self.chat_history_frame.pack(fill="both", expand=True, padx=5, pady=5)
            self.chat_history_visible = True
            self.update_chat_list()

    def upload_chat(self):
        if self.current_chat in self.chat_sessions:
            chat = self.chat_sessions[self.current_chat]
            messages = "\n".join([f"{msg['sender']}: {msg['text']}" for msg in chat["messages"]])
            upload_dir = "chat_uploads"
            os.makedirs(upload_dir, exist_ok=True)
            timestamp = chat["timestamp"].replace(" ", "_").replace(":", "-")
            filename = f"chat_{timestamp}_{uuid.uuid4()}.txt"
            filepath = os.path.join(upload_dir, filename)
            with open(filepath, "w") as f:
                f.write(messages)
            share_link = f"https://your-cloud-service.com/share/{filename}"
            self.add_message("Bot", f"Chat uploaded. Share this link: {share_link}")

    def load_chat_from_link(self, url):
        try:
            if url.startswith("https://your-cloud-service.com/share/"):
                filename = url.split("/")[-1]
                filepath = os.path.join("chat_uploads", filename)
                if not os.path.exists(filepath):
                    self.add_message("Bot", "Chat file not found.")
                    return
                with open(filepath, "r") as f:
                    chat_content = f.read()
            else:
                self.add_message("Bot", "Invalid link format.")
                return
            chat_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            self.chat_sessions[chat_id] = {
                "id": chat_id,
                "timestamp": timestamp,
                "title": f"Loaded Chat {len(self.chat_sessions) + 1}",
                "messages": []
            }
            self.current_chat = chat_id
            lines = chat_content.strip().split("\n")
            for line in lines:
                if line.strip():
                    try:
                        sender, text = line.split(": ", 1)
                        self.chat_sessions[chat_id]["messages"].append({
                            "sender": sender,
                            "text": text,
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                    except ValueError:
                        self.chat_sessions[chat_id]["messages"].append({
                            "sender": "Bot",
                            "text": line,
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
            self.chat_display.configure(state="normal")
            self.chat_display.delete("1.0", "end")
            for msg in self.chat_sessions[chat_id]["messages"]:
                self.chat_display.insert("end", f"{msg['sender']}: {msg['text']}\n\n")
            self.chat_display.configure(state="disabled")
            self.update_chat_list()
            self.add_message("Bot", "Chat loaded successfully from the link.")
        except Exception as e:
            self.add_message("Bot", f"Error loading chat: {str(e)}")

    def open_cbt_tools(self):
        if self.cbt_window is not None and self.cbt_window.winfo_exists():
            self.cbt_window.focus()
            return
        self.cbt_window = ctk.CTkToplevel(self)
        self.cbt_window.title("CBT Tools for ADHD")
        self.cbt_window.configure(fg_color="#1C2526")
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = screen_width // 2
        window_height = screen_height // 2
        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2
        self.cbt_window.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        ctk_tabs = ctk.CTkTabview(
            self.cbt_window,
            fg_color="#232222",
            segmented_button_fg_color="#555555",
            segmented_button_selected_color="#a2a2d0",
            segmented_button_selected_hover_color="#4682B4",
            text_color="white"
        )
        ctk_tabs.pack(fill="both", expand=True, padx=5, pady=5)
        ctk_tabs.add("Thought Records")
        ctk_tabs.add("Behavioral Activation")
        ctk_tabs.add("Stimulus Control")
        ctk_tabs.add("Problem Solving")
        ctk_tabs.add("Exposure Therapy")
        thought_records_frame = ctk_tabs.tab("Thought Records")
        thought_records_label = ctk.CTkLabel(
            thought_records_frame,
            text="🧠 Cognitive Restructuring",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        thought_records_label.pack(pady=10)
        self.thought_entry = ctk.CTkEntry(
            thought_records_frame,
            placeholder_text="Enter a negative thought",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.thought_entry.pack(pady=5)
        self.evidence_for_entry = ctk.CTkEntry(
            thought_records_frame,
            placeholder_text="Evidence supporting this thought",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.evidence_for_entry.pack(pady=5)
        self.evidence_against_entry = ctk.CTkEntry(
            thought_records_frame,
            placeholder_text="Evidence against this thought",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.evidence_against_entry.pack(pady=5)
        self.balanced_thought_entry = ctk.CTkEntry(
            thought_records_frame,
            placeholder_text="Balanced thought",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.balanced_thought_entry.pack(pady=5)
        thought_buttons_frame = ctk.CTkFrame(thought_records_frame, fg_color="transparent")
        thought_buttons_frame.pack(pady=5)
        ctk.CTkButton(
            thought_buttons_frame,
            text="💾 Save Thought Record",
            command=self.save_thought_record,
            font=("Times New Roman", 14),
            fg_color="#1E90FF",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            thought_buttons_frame,
            text="📜 View History",
            command=self.view_thought_records,
            font=("Times New Roman", 14),
            fg_color="#555555",
            hover_color="#777777"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            thought_buttons_frame,
            text="🗑️ Clear History",
            command=self.clear_thought_records,
            font=("Times New Roman", 14),
            fg_color="#FF4500",
            hover_color="#FF6347"
        ).pack(side="left", padx=3)
        self.thought_history_frame = ctk.CTkScrollableFrame(thought_records_frame, height=100, fg_color="transparent")
        self.thought_history_frame.pack(fill="x", padx=5, pady=5)
        behavioral_frame = ctk_tabs.tab("Behavioral Activation")
        behavioral_label = ctk.CTkLabel(
            behavioral_frame,
            text="🏃 Behavioral Activation",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        behavioral_label.pack(pady=10)
        self.starter_task_entry = ctk.CTkEntry(
            behavioral_frame,
            placeholder_text="Enter a starter task",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.starter_task_entry.pack(pady=5)
        self.reward_entry = ctk.CTkEntry(
            behavioral_frame,
            placeholder_text="Enter a reward (e.g., coffee)",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.reward_entry.pack(pady=5)
        self.behavioral_duration_entry = ctk.CTkEntry(
            behavioral_frame,
            placeholder_text="Duration (minutes, default 5)",
            width=150,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.behavioral_duration_entry.pack(pady=5)
        behavioral_buttons_frame = ctk.CTkFrame(behavioral_frame, fg_color="transparent")
        behavioral_buttons_frame.pack(pady=5)
        ctk.CTkButton(
            behavioral_buttons_frame,
            text="▶ Start Task",
            command=self.start_behavioral_task,
            font=("Times New Roman", 14),
            fg_color="#1E90FF",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            behavioral_buttons_frame,
            text="⏹ Stop Task",
            command=self.stop_behavioral_task,
            font=("Times New Roman", 14),
            fg_color="#FF4500",
            hover_color="#FF6347"
        ).pack(side="left", padx=3)
        self.behavioral_timer_label = ctk.CTkLabel(
            behavioral_frame,
            text="",
            font=("Times New Roman", 14),
            text_color="white"
        )
        self.behavioral_timer_label.pack(pady=5)
        self.behavioral_streak_label = ctk.CTkLabel(
            behavioral_frame,
            text=f"🔥 Streak: {self.cbt_tools.behavioral_streak} tasks completed",
            font=("Times New Roman", 14),
            text_color="white"
        )
        self.behavioral_streak_label.pack(pady=5)
        stimulus_frame = ctk_tabs.tab("Stimulus Control")
        stimulus_label = ctk.CTkLabel(
            stimulus_frame,
            text="🎯 Stimulus Control for Focus",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        stimulus_label.pack(pady=10)
        checklist_state = self.cbt_tools.load_stimulus_control_state()
        self.focus_zone_checklist = {
            "Clean desk": ctk.BooleanVar(value=checklist_state.get("Clean desk", False)),
            "Noise-canceling headphones": ctk.BooleanVar(value=checklist_state.get("Noise-canceling headphones", False)),
            "Turn off notifications": ctk.BooleanVar(value=checklist_state.get("Turn off notifications", False))
        }
        for task, var in self.focus_zone_checklist.items():
            checkbox = ctk.CTkCheckBox(
                stimulus_frame,
                text=f"✅ {task}",
                variable=var,
                font=("Times New Roman", 14),
                text_color="white",
                fg_color="#555555",
                checkmark_color="#a2a2d0",
                command=self.save_stimulus_control_state
            )
            checkbox.pack(anchor="w", padx=10, pady=2)
        stimulus_buttons_frame = ctk.CTkFrame(stimulus_frame, fg_color="transparent")
        stimulus_buttons_frame.pack(pady=5)
        button_text = "⏹ Stop Background Sounds" if self.cbt_tools.sounds_playing else "▶ Play Background Sounds"
        self.sounds_btn = ctk.CTkButton(
            stimulus_buttons_frame,
            text=button_text,
            command=self.toggle_background_sounds,
            font=("Times New Roman", 14),
            fg_color="#1E90FF",
            hover_color="#4682B4"
        )
        self.sounds_btn.pack()
        problem_solving_frame = ctk_tabs.tab("Problem Solving")
        problem_solving_label = ctk.CTkLabel(
            problem_solving_frame,
            text="💡 Problem-Solving Worksheet",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        problem_solving_label.pack(pady=10)
        self.problem_entry = ctk.CTkEntry(
            problem_solving_frame,
            placeholder_text="Define the problem",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.problem_entry.pack(pady=5)
        self.solutions_entry = ctk.CTkEntry(
            problem_solving_frame,
            placeholder_text="List possible solutions",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.solutions_entry.pack(pady=5)
        self.chosen_solution_entry = ctk.CTkEntry(
            problem_solving_frame,
            placeholder_text="Pick one to try",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.chosen_solution_entry.pack(pady=5)
        problem_buttons_frame = ctk.CTkFrame(problem_solving_frame, fg_color="transparent")
        problem_buttons_frame.pack(pady=5)
        ctk.CTkButton(
            problem_buttons_frame,
            text="💾 Save Worksheet",
            command=self.save_problem_solving,
            font=("Times New Roman", 14),
            fg_color="#1E90FF",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            problem_buttons_frame,
            text="📜 View History",
            command=self.view_problem_solving,
            font=("Times New Roman", 14),
            fg_color="#555555",
            hover_color="#777777"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            problem_buttons_frame,
            text="🗑️ Clear History",
            command=self.clear_problem_solving,
            font=("Times New Roman", 14),
            fg_color="#FF4500",
            hover_color="#FF6347"
        ).pack(side="left", padx=3)
        self.problem_history_frame = ctk.CTkScrollableFrame(problem_solving_frame, height=100, fg_color="transparent")
        self.problem_history_frame.pack(fill="x", padx=5, pady=5)
        exposure_frame = ctk_tabs.tab("Exposure Therapy")
        exposure_label = ctk.CTkLabel(
            exposure_frame,
            text="🛡️ Exposure Therapy for Anxiety",
            font=("Times New Roman", 20, "bold"),
            text_color="white"
        )
        exposure_label.pack(pady=10)
        self.exposure_task_entry = ctk.CTkEntry(
            exposure_frame,
            placeholder_text="Enter a small exposure task",
            width=300,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.exposure_task_entry.pack(pady=5)
        self.exposure_duration_entry = ctk.CTkEntry(
            exposure_frame,
            placeholder_text="Duration (minutes)",
            width=100,
            font=("Times New Roman", 16),
            fg_color="#444444",
            text_color="white",
            border_color="#555555"
        )
        self.exposure_duration_entry.pack(pady=5)
        exposure_buttons_frame = ctk.CTkFrame(exposure_frame, fg_color="transparent")
        exposure_buttons_frame.pack(pady=5)
        ctk.CTkButton(
            exposure_buttons_frame,
            text="▶ Start Exposure",
            command=self.start_exposure_task,
            font=("Times New Roman", 14),
            fg_color="#1E90FF",
            hover_color="#4682B4"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            exposure_buttons_frame,
            text="⏹ Stop Exposure",
            command=self.stop_exposure_task,
            font=("Times New Roman", 14),
            fg_color="#FF4500",
            hover_color="#FF6347"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            exposure_buttons_frame,
            text="⬆️ Increase Duration",
            command=self.increase_exposure_duration,
            font=("Times New Roman", 14),
            fg_color="#555555",
            hover_color="#777777"
        ).pack(side="left", padx=3)
        self.exposure_timer_label = ctk.CTkLabel(
            exposure_frame,
            text="",
            font=("Times New Roman", 14),
            text_color="white"
        )
        self.exposure_timer_label.pack(pady=5)
        self.exposure_progress = ctk.CTkProgressBar(
            exposure_frame,
            width=200,
            fg_color="#555555",
            progress_color="#a2a2d0"
        )
        self.exposure_progress.pack(pady=5)
        self.exposure_progress.set(0)
        self.exposure_message_label = ctk.CTkLabel(
            exposure_frame,
            text=self.cbt_tools.get_exposure_message(),
            font=("Times New Roman", 14),
            wraplength=300,
            text_color="white"
        )
        self.exposure_message_label.pack(pady=5)

    def save_thought_record(self):
        thought = self.thought_entry.get().strip()
        evidence_for = self.evidence_for_entry.get().strip()
        evidence_against = self.evidence_against_entry.get().strip()
        balanced_thought = self.balanced_thought_entry.get().strip()
        success, message = self.cbt_tools.save_thought_record(thought, evidence_for, evidence_against, balanced_thought)
        self.add_message("Bot", message)
        if success:
            self.clear_thought_entries()
            self.view_thought_records()

    def clear_thought_entries(self):
        for entry in [self.thought_entry, self.evidence_for_entry, self.evidence_against_entry, self.balanced_thought_entry]:
            entry.delete(0, "end")

    def view_thought_records(self):
        for widget in self.thought_history_frame.winfo_children():
            widget.destroy()
        records = self.cbt_tools.get_thought_records()
        if not records:
            ctk.CTkLabel(
                self.thought_history_frame,
                text="No thought records yet.",
                font=("Times New Roman", 14),
                text_color="white"
            ).pack(pady=5)
            return
        for record in records:
            record_frame = ctk.CTkFrame(self.thought_history_frame, fg_color="transparent")
            record_frame.pack(fill="x", padx=5, pady=2)
            ctk.CTkLabel(
                record_frame,
                text=record.strip(),
                font=("Times New Roman", 12),
                anchor="w",
                wraplength=250,
                text_color="white"
            ).pack(pady=2, padx=5)

    def clear_thought_records(self):
        success, message = self.cbt_tools.clear_thought_records()
        self.add_message("Bot", message)
        if success:
            self.view_thought_records()

    def start_behavioral_task(self):
        task = self.starter_task_entry.get().strip()
        reward = self.reward_entry.get().strip()
        duration_str = self.behavioral_duration_entry.get().strip()
        duration = int(duration_str) if duration_str else 5
        success, message = self.cbt_tools.start_behavioral_task(
            task,
            reward,
            duration,
            self.safe_display_notification,
            lambda text: self.behavioral_timer_label.configure(text=text),
            lambda streak: self.behavioral_streak_label.configure(text=f"🔥 Streak: {streak} tasks completed")
        )
        self.add_message("Bot", message)

    def stop_behavioral_task(self):
        success, message = self.cbt_tools.stop_behavioral_task()
        self.add_message("Bot", message)
        if success:
            self.behavioral_timer_label.configure(text="Timer stopped.")

    def toggle_background_sounds(self):
        playing, message, button_text = self.cbt_tools.toggle_background_sounds()
        self.sounds_btn.configure(text=button_text)
        self.add_message("Bot", message)

    def save_stimulus_control_state(self):
        checklist_state = {task: var.get() for task, var in self.focus_zone_checklist.items()}
        self.cbt_tools.save_stimulus_control_state(checklist_state)

    def save_problem_solving(self):
        problem = self.problem_entry.get().strip()
        solutions = self.solutions_entry.get().strip()
        chosen_solution = self.chosen_solution_entry.get().strip()
        success, message = self.cbt_tools.save_problem_solving(problem, solutions, chosen_solution)
        self.add_message("Bot", message)
        if success:
            self.clear_problem_solving_entries()
            self.view_problem_solving()

    def clear_problem_solving_entries(self):
        for entry in [self.problem_entry, self.solutions_entry, self.chosen_solution_entry]:
            entry.delete(0, "end")

    def view_problem_solving(self):
        for widget in self.problem_history_frame.winfo_children():
            widget.destroy()
        records = self.cbt_tools.get_problem_solving_records()
        if not records:
            ctk.CTkLabel(
                self.problem_history_frame,
                text="No problem-solving records yet.",
                font=("Times New Roman", 14),
                text_color="white"
            ).pack(pady=5)
            return
        for record in records:
            record_frame = ctk.CTkFrame(self.problem_history_frame, fg_color="transparent")
            record_frame.pack(fill="x", padx=5, pady=2)
            ctk.CTkLabel(
                record_frame,
                text=record.strip(),
                font=("Times New Roman", 12),
                anchor="w",
                wraplength=250,
                text_color="white"
            ).pack(pady=2, padx=5)

    def clear_problem_solving(self):
        success, message = self.cbt_tools.clear_problem_solving()
        self.add_message("Bot", message)
        if success:
            self.view_problem_solving()

    def start_exposure_task(self):
        task = self.exposure_task_entry.get().strip()
        duration_str = self.exposure_duration_entry.get().strip()
        duration = int(duration_str) if duration_str else 5
        success, message = self.cbt_tools.start_exposure_task(
            task,
            duration,
            self.safe_display_notification,
            lambda text: self.exposure_timer_label.configure(text=text),
            lambda progress: self.exposure_progress.set(progress),
            lambda message: self.exposure_message_label.configure(text=message)
        )
        self.add_message("Bot", message)

    def stop_exposure_task(self):
        success, message = self.cbt_tools.stop_exposure_task()
        self.add_message("Bot", message)
        if success:
            self.exposure_timer_label.configure(text="Exposure stopped.")
            self.exposure_progress.set(0)

    def increase_exposure_duration(self):
        duration_str = self.exposure_duration_entry.get().strip()
        duration = int(duration_str) if duration_str else 5
        duration += 1
        self.exposure_duration_entry.delete(0, "end")
        self.exposure_duration_entry.insert(0, str(duration))
        self.add_message("Bot", f"Exposure duration increased to {duration} minutes.")

    def validate_time_format(self, time_str):
        try:
            time_obj = datetime.strptime(time_str, "%I:%M %p")
            return time_obj.strftime("%H:%M")
        except ValueError:
            return None

    def convert_to_12hour(self, time_str):
        if time_str == "Not set":
            return time_str
        try:
            time_obj = datetime.strptime(time_str, "%H:%M")
            return time_obj.strftime("%I:%M %p")
        except ValueError:
            return time_str

    def toggle_theme(self):
        self.appearance_mode = "light" if self.appearance_mode == "dark" else "dark"
        ctk.set_appearance_mode(self.appearance_mode)
        self.add_message("Bot", f"Switched to {self.appearance_mode} mode.")

    def create_new_chat(self):
        chat_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.chat_sessions[chat_id] = {
            "id": chat_id,
            "timestamp": timestamp,
            "title": f"Chat {len(self.chat_sessions) + 1}",
            "messages": []
        }
        self.current_chat = chat_id
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.configure(state="disabled")
        self.update_chat_list()
        self.add_message("Bot", "New chat started. How can I assist you today?")

    def update_chat_list(self):
        for widget in self.chat_history_frame.winfo_children():
            widget.destroy()
        for chat_id, chat in self.chat_sessions.items():
            chat_frame = ctk.CTkFrame(self.chat_history_frame, fg_color="transparent")
            chat_frame.pack(fill="x", padx=5, pady=2)
            chat_btn = ctk.CTkButton(
                chat_frame,
                text=f"{chat['title']} ({chat['timestamp']})",
                command=lambda cid=chat_id: self.load_chat(cid),
                font=("Times New Roman", 14),
                fg_color="#555555",
                hover_color="#777777",
                anchor="w"
            )
            chat_btn.pack(side="left", fill="x", expand=True)
            delete_chat_btn = ctk.CTkButton(
                chat_frame,
                text="🗑️",
                width=30,
                command=lambda cid=chat_id: self.delete_chat(cid),
                font=("Times New Roman", 12),
                fg_color="#FF4500",
                hover_color="#FF6347"
            )
            delete_chat_btn.pack(side="right", padx=2)

    def load_chat(self, chat_id):
        if chat_id in self.chat_sessions:
            self.current_chat = chat_id
            self.chat_display.configure(state="normal")
            self.chat_display.delete("1.0", "end")
            for msg in self.chat_sessions[chat_id]["messages"]:
                self.chat_display.insert("end", f"{msg['sender']}: {msg['text']}\n\n")
            self.chat_display.configure(state="disabled")
            self.add_message("Bot", "Loaded chat.")

    def delete_chat(self, chat_id):
        if chat_id in self.chat_sessions:
            del self.chat_sessions[chat_id]
            if self.current_chat == chat_id:
                self.create_new_chat()
            self.update_chat_list()
            self.add_message("Bot", "Chat deleted.")

    def add_message(self, sender, message):
        if self.current_chat in self.chat_sessions:
            self.chat_sessions[self.current_chat]["messages"].append({
                "sender": sender,
                "text": message,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            self.chat_display.configure(state="normal")
            self.chat_display.insert("end", f"{sender}: {message}\n\n")
            self.chat_display.see("end")
            self.chat_display.configure(state="disabled")

    def send_message(self):
        user_message = self.user_input.get().strip()
        if not user_message:
            return
        self.add_message("User", user_message)
        self.user_input.delete(0, "end")
        threading.Thread(target=self.process_message, args=(user_message,), daemon=True).start()

    def process_message(self, message):
        message_lower = message.lower()
        if "set reminder" in message_lower:
            parts = message.split(" to ")
            if len(parts) > 1:
                task = parts[0].replace("set reminder", "").strip()
                time_str = parts[1].strip()
                time_24h = self.validate_time_format(time_str)
                if time_24h:
                    add_task(task, time_24h, callback=self.safe_display_notification)
                    self.update_reminders_list()
                    self.add_message("Bot", f"Reminder set for: {task} at {self.convert_to_12hour(time_24h)}")
                else:
                    self.add_message("Bot", "Invalid time format. Please use HH:MM AM/PM (e.g., 02:30 PM).")
            else:
                self.add_message("Bot", "Please specify a task and time (e.g., 'set reminder to call John at 2:30 PM').")
        elif "show tasks" in message_lower:
            tasks = get_tasks()
            if not tasks:
                self.add_message("Bot", "No tasks found.")
            else:
                pending = [task for task in tasks if task.get("status") != "completed"]
                if not pending:
                    self.add_message("Bot", "No pending tasks.")
                else:
                    task_list = "\n".join([
                        f"- {task['task']} (Due: {self.convert_to_12hour(task.get('due_time', 'Not set'))}, Priority: {task.get('priority', 'Low')})"
                        for task in pending
                    ])
                    self.add_message("Bot", f"Pending tasks:\n{task_list}")
        elif "focus mode" in message_lower:
            self.toggle_focus_mode()
        elif "sync data" in message_lower:
            self.sync_data()
        elif "load chat from link" in message_lower:
            url = message.split("link", 1)[-1].strip()
            if url:
                self.load_chat_from_link(url)
            else:
                self.add_message("Bot", "Please provide a link to load the chat.")
        elif "show affirmation" in message_lower:
            self.show_next_affirmation()
        else:
            self.add_message("Bot", "I’m here to help! Try setting a reminder, enabling focus mode, or asking for an affirmation.")

    def safe_display_notification(self, title, message):
        def display():
            if self.notification_popup and self.notification_popup.winfo_exists():
                self.notification_popup.destroy()
            self.notification_popup = ctk.CTkToplevel(self)
            self.notification_popup.title(title)
            self.notification_popup.geometry("300x150")
            self.notification_popup.configure(fg_color="#1C2526")
            label = ctk.CTkLabel(
                self.notification_popup,
                text=message,
                font=("Times New Roman", 14),
                wraplength=250,
                text_color="white"
            )
            label.pack(pady=20)
            dismiss_btn = ctk.CTkButton(
                self.notification_popup,
                text="Dismiss",
                command=self.notification_popup.destroy,
                font=("Times New Roman", 14),
                fg_color="#a2a2d0",
                hover_color="#777777"
            )
            dismiss_btn.pack(pady=10)
            self.notification_popup.after(10000, self.notification_popup.destroy)
        self.after(0, display)

    def speak_last_response(self):
        if self.current_chat in self.chat_sessions:
            messages = self.chat_sessions[self.current_chat]["messages"]
            bot_messages = [msg["text"] for msg in messages if msg["sender"] == "Bot"]
            if bot_messages:
                last_response = bot_messages[-1]
                threading.Thread(target=lambda: speak_text(last_response), daemon=True).start()

    def toggle_pomodoro(self):
        if not self.pomodoro_running:
            self.pomodoro_running = True
            self.pomodoro_start_btn.configure(text="⏸ Pause")
            self.pomodoro_phase = "Work"
            self.pomodoro_status.configure(text="Work Session")
            self.start_pomodoro_timer(25 * 60)
        else:
            self.pomodoro_running = False
            self.pomodoro_start_btn.configure(text="▶ Start")
            self.pomodoro_status.configure(text="Paused")
            if self.timer_thread and self.timer_thread.is_alive():
                self.timer_thread.cancel()

    def reset_pomodoro(self):
        self.pomodoro_running = False
        self.pomodoro_phase = "Work"
        self.pomodoro_count = 0
        self.pomodoro_start_btn.configure(text="▶ Start")
        self.pomodoro_display.configure(text="25:00")
        self.pomodoro_status.configure(text="Ready to start")

    def start_pomodoro_timer(self):
        if not self.pomodoro_running:
            return

        current_text = self.pomodoro_display.cget("text")
        minutes, seconds = map(int, current_text.split(":"))
        total_seconds = minutes * 60 + seconds

        if total_seconds <= 0:
            self.handle_pomodoro_completion()
            return

        total_seconds -= 1
        new_minutes = total_seconds // 60
        new_seconds = total_seconds % 60
        self.pomodoro_display.configure(text=f"{new_minutes:02d}:{new_seconds:02d}")
        self.after(1000, self.start_pomodoro_timer)

    def handle_pomodoro_completion(self):
        self.safe_display_notification(
            title=f"Pomodoro {self.pomodoro_phase} Completed",
            message=f"Your {self.pomodoro_phase} phase has ended."
        )

        if self.pomodoro_phase == "Work":
            self.pomodoro_count += 1
            if self.pomodoro_count % 4 == 0:
                self.pomodoro_phase = "Long Break"
                self.pomodoro_display.configure(text="15:00")
                self.pomodoro_status.configure(text="Long Break")
            else:
                self.pomodoro_phase = "Break"
                self.pomodoro_display.configure(text="05:00")
                self.pomodoro_status.configure(text="Short Break")
        else:
            self.pomodoro_phase = "Work"
            self.pomodoro_display.configure(text="25:00")
            self.pomodoro_status.configure(text=f"Pomodoro #{self.pomodoro_count + 1}")

        self.show_next_affirmation()
        self.start_pomodoro_timer()

if __name__ == "__main__":
    app = ChatApp()
    app.mainloop()
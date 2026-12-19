import json
import os
import time
from datetime import datetime, timedelta
import platform
import subprocess
import threading
import uuid

task_file = "assets/tasks.json"
active_reminders = {}

def add_task(task_text, due_time=None, priority="Low", callback=None):
    tasks = get_tasks()
    print(f"Adding task: {task_text}, due_time: {due_time}, priority: {priority}")
    
    existing_task = next((task for task in tasks if task["task"].lower() == task_text.lower()), None)
    if existing_task:
        if due_time is not None:
            existing_task["due_time"] = due_time
            existing_task["notified"] = False
            existing_task["status"] = "pending"
            existing_task["priority"] = priority
            if existing_task["id"] in active_reminders:
                _, cancel_event = active_reminders[existing_task["id"]]
                cancel_event.set()
                del active_reminders[existing_task["id"]]
            schedule_reminder(existing_task["id"], task_text, due_time, callback)
        _save_tasks(tasks)
        print(f"Updated existing task: {existing_task}")
        return existing_task
    
    task_id = str(uuid.uuid4())
    new_task = {
        "id": task_id,
        "task": task_text,
        "status": "pending",
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "notified": False,
        "due_time": due_time,
        "priority": priority
    }
    
    if due_time is not None:
        schedule_reminder(task_id, task_text, due_time, callback)
    
    tasks.append(new_task)
    _save_tasks(tasks)
    print(f"Added new task: {new_task}")
    return new_task

def get_tasks():
    if not os.path.exists(task_file):
        os.makedirs(os.path.dirname(task_file), exist_ok=True)
        with open(task_file, "w") as f:
            json.dump([], f)
        return []
    
    try:
        with open(task_file, "r") as f:
            content = f.read().strip()
            if not content:
                return []
            tasks = json.loads(content)
            print(f"Raw tasks from file: {tasks}")
            
            for task in tasks:
                if "id" not in task:
                    task["id"] = str(uuid.uuid4())
                if "notified" not in task:
                    task["notified"] = False
                if "status" not in task:
                    task["status"] = "pending"
                if "priority" not in task:
                    task["priority"] = "Low"
                
            current_time = datetime.now()
            for task in tasks[:]:
                if task.get("notified") and task.get("due_time") and task.get("status") == "pending":
                    due_str = f"{current_time.strftime('%Y-%m-%d')} {task['due_time']}:00"
                    try:
                        due_time = datetime.strptime(due_str, "%Y-%m-%d %H:%M:%S")
                        if due_time < current_time - timedelta(hours=1):
                            task["status"] = "completed"
                            print(f"Marked task as completed due to overdue: {task}")
                    except ValueError:
                        print(f"Invalid due_time format in task: {task}")
            
            sorted_tasks = sorted(tasks, key=lambda x: (
                x.get("status") == "completed",
                x.get("due_time", "23:59") if x.get("due_time") else "23:59",
                x.get("created", "")
            ))
            print(f"Sorted tasks: {sorted_tasks}")
            return sorted_tasks
    except json.JSONDecodeError as e:
        print(f"Warning: Corrupted task file at {task_file}, resetting to empty list: {e}")
        return []
    except IOError as e:
        print(f"Error reading task file: {e}")
        return []

def get_task_by_id(task_id):
    task = next((task for task in get_tasks() if task["id"] == task_id), None)
    print(f"Retrieved task by ID {task_id}: {task}")
    return task

def complete_task(task_id):
    tasks = get_tasks()
    for task in tasks:
        if task["id"] == task_id:
            if "status" not in task:
                task["status"] = "pending"
            
            if task["status"] == "completed":
                task["status"] = "pending"
                task["notified"] = False
                if task.get("due_time"):
                    schedule_reminder(task["id"], task["task"], task["due_time"])
            else:
                task["status"] = "completed"
                task["notified"] = True
                if task_id in active_reminders:
                    _, cancel_event = active_reminders[task_id]
                    cancel_event.set()
                    del active_reminders[task_id]
            print(f"Updated task status: {task}")
            break
    _save_tasks(tasks)

def delete_tasks(task_ids):
    tasks = get_tasks()
    tasks = [task for task in tasks if task["id"] not in task_ids]
    for task_id in task_ids:
        if task_id in active_reminders:
            _, cancel_event = active_reminders[task_id]
            cancel_event.set()
            del active_reminders[task_id]
    _save_tasks(tasks)
    print(f"Deleted tasks with IDs: {task_ids}, remaining tasks: {tasks}")

def _save_tasks(tasks):
    try:
        os.makedirs(os.path.dirname(task_file), exist_ok=True)
        with open(task_file, "w") as f:
            json.dump(tasks, f, indent=2)
        print(f"Saved tasks to {task_file}: {tasks}")
    except IOError as e:
        print(f"Error saving tasks: {e}")
        raise

def schedule_reminder(task_id, task_text, due_time, callback=None):
    print(f"Scheduling reminder for {task_text} at {due_time}")
    cancel_event = threading.Event()

    def reminder_thread():
        while not cancel_event.is_set():
            current_time = datetime.now()
            due_str = f"{current_time.strftime('%Y-%m-%d')} {due_time}:00"
            try:
                due_datetime = datetime.strptime(due_str, "%Y-%m-%d %H:%M:%S")
                if due_datetime < current_time:
                    due_datetime += timedelta(days=1)
                delay_seconds = max(0, (due_datetime - current_time).total_seconds())
                print(f"Task {task_text} scheduled to trigger in {delay_seconds} seconds")
                
                if cancel_event.wait(timeout=delay_seconds):
                    print(f"Reminder for {task_text} was cancelled before triggering.")
                    break
                
                task = get_task_by_id(task_id)
                if task and task.get("status") == "pending" and not task.get("notified", False):
                    task["notified"] = True
                    _save_tasks(get_tasks())
                    print(f"Reminder triggered for {task_text}, task updated: {task}")
                    play_sound()
                    show_notification("Task Reminder", f"Time to: {task_text}", callback)
                    break
                else:
                    print(f"Task {task_text} not notified: status={task.get('status')}, notified={task.get('notified')}")
                    break
            except ValueError as e:
                print(f"Error parsing due time for {task_text}: {e}")
                break

        if task_id in active_reminders:
            del active_reminders[task_id]

    thread = threading.Thread(target=reminder_thread)
    thread.daemon = True
    active_reminders[task_id] = (thread, cancel_event)
    thread.start()

def play_sound():
    print(f"Attempting to play sound on OS: {platform.system()}")
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sound_file = os.path.join(current_dir, "..", "assets", "notify.wav")
    sound_file = os.path.abspath(sound_file)
    print(f"Resolved sound file path: {sound_file}")
    if not os.path.exists(sound_file):
        print(f"Sound file {sound_file} does not exist")
        raise FileNotFoundError(f"Sound file {sound_file} does not exist")
    if platform.system() == "Windows":
        try:
            import winsound
            print("Playing sound via winsound")
            winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
            time.sleep(3)
            winsound.PlaySound(None, 0)
            print("Played sound via winsound for 3 seconds")
            return
        except Exception as e:
            print(f"winsound failed: {str(e)}")
    try:
        import pygame
        print("Initializing pygame mixer")
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        print("Pygame mixer initialized successfully")
        print(f"Loading sound file: {sound_file}")
        sound = pygame.mixer.Sound(sound_file)
        print("Sound file loaded successfully")
        duration_ms = sound.get_length() * 1000
        print(f"Sound duration: {duration_ms / 1000} seconds")
        target_duration_ms = 3000
        if duration_ms < target_duration_ms:
            loops_needed = int(target_duration_ms / duration_ms) + 1
            print(f"Sound is shorter than 3 seconds, looping {loops_needed - 1} times")
            sound.play(loops=loops_needed - 1)
            pygame.time.wait(target_duration_ms)
        else:
            print("Sound is longer than 3 seconds, playing once")
            sound.play()
            pygame.time.wait(target_duration_ms)
        print(f"Played sound {sound_file} via pygame for 3 seconds")
        pygame.mixer.quit()
    except Exception as e:
        print(f"Failed to play sound via pygame: {str(e)}")
        if platform.system() == "Windows":
            try:
                import winsound
                print("Falling back to winsound.Beep")
                winsound.Beep(1000, 3000)
                print("Played sound via winsound.Beep as fallback for 3 seconds")
            except Exception as winsound_error:
                print(f"winsound.Beep failed: {winsound_error}")
                try:
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                    for _ in range(3):
                        winsound.MessageBeep(winsound.MB_ICONASTERISK)
                        time.sleep(1)
                    print("Played MessageBeep as additional fallback for approximately 3 seconds")
                except Exception as mb_error:
                    print(f"MessageBeep fallback failed: {mb_error}")
        try:
            for _ in range(3):
                print('\a')
                time.sleep(1)
            print("Attempted to play system bell as final fallback for 3 seconds")
        except Exception as bell_error:
            print(f"System bell failed: {bell_error}")

def show_notification(title, message, callback=None):
    if callback:
        print(f"Calling notification callback with title: {title}, message: {message}")
        callback(title, message)
    else:
        print(f"No callback provided for notification: {title} - {message}")

def get_due_tasks(current_time):
    tasks = get_tasks()
    due_tasks = [
        task for task in tasks
        if task.get("status") != "completed"
        and task.get("due_time") == current_time
        and not task.get("notified", False)
    ]
    return due_tasks
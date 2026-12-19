# ADHD Assistant – AI-Powered Chatbot

## Project Overview

The ADHD Assistant is an AI-powered desktop application designed to support individuals with Attention Deficit Hyperactivity Disorder (ADHD) in managing daily tasks, improving focus, organizing routines and developing positive habits.

The application integrates conversational artificial intelligence, productivity tools, Cognitive Behavioural Therapy (CBT)-inspired exercises and voice interaction into a user-friendly graphical interface.

## Key Features

- **AI-Powered Chatbot:** Integrates the Cohere API to generate conversational responses and actionable suggestions.
- **Voice Interaction:** Supports speech recognition and text-to-speech functionality.
- **Task Management:** Allows users to create, prioritize, complete and delete tasks.
- **Smart Reminders:** Provides scheduled reminders with audio notifications.
- **Pomodoro Timer:** Supports structured work sessions and breaks.
- **CBT-Inspired Tools:** Includes thought recording, behavioural activation and problem-solving worksheets.
- **Mindfulness Exercises:** Implements the 5-4-3-2-1 sensory grounding technique.
- **Focus Mode:** Minimizes interface distractions.
- **Gamification:** Encourages task completion through streaks and achievement badges.
- **Productivity Visualization:** Generates charts to track completed tasks.
- **Positive Affirmations:** Provides motivational messages.
- **Routine Templates:** Includes morning, work and evening routine templates.
- **Chat History:** Supports conversation management and local chat exports.
- **Customizable Interface:** Provides theme switching and collapsible navigation panels.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| CustomTkinter | Graphical user interface |
| Cohere API | Generative AI integration |
| SpeechRecognition | Voice input processing |
| Pyttsx3 | Text-to-speech conversion |
| Matplotlib | Productivity visualization |
| NumPy | Numerical operations |
| JSON | Local data storage |
| Threading | Background timers and asynchronous operations |
| Pygame | Audio notification support |
| Schedule | Task scheduling support |

## Project Structure

| File | Description |
|---|---|
| mainwindow.py | Main application interface |
| chatbotlogic.py | AI chatbot and Cohere API integration |
| cbttools.py | CBT-inspired exercises and thought records |
| mindfulness.py | Guided mindfulness exercises |
| pomodorotimer.py | Focus timer functionality |
| reminderhandler.py | Task management and scheduled reminders |
| speechutils.py | Speech recognition and text-to-speech |
| tasks.json | Task data storage |
| gamification.json | Achievement and streak tracking |
| stimulus_control.json | Distraction management checklist |
| affirmation.txt | Positive affirmation collection |
| notify.wav | Reminder notification sound |

## System Architecture

User Interface → Python Application Logic → AI API and Productivity Modules → Local Data Storage

The application follows a modular architecture that separates the graphical interface, AI integration, speech processing, productivity tools and data management.

## Installation and Setup

1. Install Python 3.12.
2. Clone or download the repository.
3. Organize the source files into their required frontend, backend and assets directories.
4. Install the required Python libraries.
5. Obtain a valid Cohere API key and configure it securely using environment variables.
6. Configure the chatbot to use a supported Cohere model.
7. Run mainwindow.py from the appropriate project directory.

Required Python packages include:

- customtkinter
- cohere
- python-dotenv
- SpeechRecognition
- pyttsx3
- PyAudio
- pocketsphinx
- matplotlib
- numpy
- pygame
- schedule

## Learning Outcomes

- Artificial intelligence and API integration.
- Python application development.
- Human-Computer Interaction (HCI).
- Graphical user interface development.
- Natural language interaction.
- Speech recognition and synthesis.
- Multithreading and event-driven programming.
- JSON-based data management.
- Data visualization.
- Modular software architecture.

## Future Enhancements

- Personalized AI recommendations.
- Secure user authentication.
- Cloud-based data synchronization.
- Mobile application integration.
- Advanced productivity analytics.
- Improved accessibility features.
- Enhanced data privacy and security.

## Project Type

Collaborative academic project combining Artificial Intelligence, Human-Computer Interaction and productivity management.

## Contributor

**S Nisha Thabassum**

Developed as part of a collaborative academic team project.

## Disclaimer

This application is an educational prototype intended for general productivity and self-management support. It is not a medical diagnostic tool or a substitute for professional healthcare advice or treatment.

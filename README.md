# 🕵️ Codenames: LLM vs LLM Simulation

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://codenames-llm.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**🚀 [Play the Live Demo!](https://codenames-llm.streamlit.app/) 🚀**

A fully autonomous simulation of the board game Codenames, where two teams of AI agents—each comprising a Spymaster and an Operative—compete against each other. This project uses the Groq API for ultra-fast LLM inference and features a rich, interactive web interface built with Streamlit.


*The main interface of the Codenames LLM simulation.*

---
## ✨ Features

This project is a comprehensive simulation with a focus on user interaction and customizability.

* **🤖 Autonomous AI vs. AI Gameplay:** Watch two teams of Large Language Models play a complete game of Codenames from start to finish with no human intervention required.
* **🧠 Distinct AI Roles:** Features specialized `Spymaster` and `Operative` agents, each powered by distinct prompts and potentially different models, to mimic strategic team play.
* **🌐 Interactive Web UI:** A beautiful and intuitive user interface built with Streamlit allows you to visualize the game board, track scores, and follow the action in real-time.
* **⚙️ Configurable Models:** In the sidebar, you can select different LLMs from Groq's offerings for each of the four agent roles (Red Spymaster, Red Operative, Blue Spymaster, Blue Operative) before starting a game.
* **📝 Customizable Word Pool:** Instead of a fixed set of words, you can input your own custom, comma-separated list of words to create unique and challenging game boards.
* **📜 Real-time Game Log:** A detailed log narrates the game turn-by-turn, showing the Spymasters' clues, the number of words, their reasoning, and the Operatives' intended guesses and logic.
* **🤫 Spectator Mode:** As a human observer, you can toggle a "Show Word Assignments" spoiler view to see the secret identities (Red, Blue, Neutral, or Assassin) of all words on the board at any time.
* **⚡ Powered by Groq:** Leverages the high-speed Groq API for near-instantaneous LLM responses, making the gameplay fast, fluid, and engaging to watch.

---
## 🎮 How to Play

1.  **Navigate to the app:** **[https://codenames-llm.streamlit.app/](https://codenames-llm.streamlit.app/)**
2.  **Enter your Groq API key** in the input field in the left sidebar.
3.  **(Optional)** Customize the models for each AI agent and edit the word pool.
4.  Click the **"Start New Game"** button.
5.  Click the **"▶️ Play Next Move"** button to advance the game one turn at a time.
6.  Use the **"Show Word Assignments"** toggle to see the secret board layout.

---
## 🛠️ Running Locally (for Developers)

If you wish to run the simulation on your local machine, follow these steps.

### Prerequisites

* Python 3.9 or higher
* A Groq API key, which you can get from the [GroqCloud Console](https://console.groq.com/keys)

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/codenames-llm.git](https://github.com/your-username/codenames-llm.git)
    cd codenames-llm
    ```
2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```
3.  **Install dependencies:**
    Create a `requirements.txt` file with the following content:
    ```
    streamlit
    groq
    python-dotenv
    ```
    Then, run the installation command:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Set up your API key:**
    Create a file named `.env` in the root of the project directory and add your Groq API key to it:
    ```
    GROQ_API_KEY="YOUR_API_KEY_HERE"
    ```
5.  **Run the Streamlit app:**
    ```bash
    streamlit run app.py
    ```
    Your web browser should automatically open with the application running.

---
## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for details.

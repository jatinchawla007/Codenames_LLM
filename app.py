import streamlit as st
import os
import random
from dotenv import load_dotenv
from groq import Groq
import json
import time

# --- Page Configuration ---
st.set_page_config(
    page_title="Codenames: LLM vs LLM",
    page_icon="🕵️",
    layout="wide"
)

# --- Default Word Pool ---
# NEW: Define a default list for the text area
DEFAULT_WORDS = (
    "Hollywood, Screen, Play, Marble, Dinosaur, Cat, Telescope, "
    "Nurse, Contract, Green, Duck, Watch, Palm, Glove, Vet, "
    "Octopus, Smuggler, State, Fantasy, Ice Cream, Whale, Ninja, "
    "Phoenix, Unicorn, Concert"
)


def create_game_board(words):
    """Creates and shuffles the Codenames game board from a given list of words."""
    random.shuffle(words)
    colors = ['red'] * 9 + ['blue'] * 8 + ['neutral'] * 7 + ['assassin'] * 1
    random.shuffle(colors)
    return {word: color for word, color in zip(words, colors)}

class GameState:
    def __init__(self, board):
        self.board = board
        self.revealed_cards = {word: False for word in board.keys()}
        self.current_turn = 'red'
        self.scores = {'red': 9, 'blue': 8}
        self.game_over = False
        self.winner = None

    def get_unrevealed_words(self):
        return [word for word, is_revealed in self.revealed_cards.items() if not is_revealed]

    def update_state(self, word, messages_log):
        if not self.revealed_cards[word]:
            self.revealed_cards[word] = True
            color = self.board[word]
            messages_log.append(f"Card '{word}' was revealed. It is **{color.upper()}**!")

            if color == 'red':
                self.scores['red'] -= 1
            elif color == 'blue':
                self.scores['blue'] -= 1
            
            if color == 'assassin':
                self.game_over = True
                self.winner = 'blue' if self.current_turn == 'red' else 'red'
                messages_log.append(f"💥 **ASSASSIN!** Team {self.winner.upper()} wins!")
            elif self.scores['red'] == 0:
                self.game_over = True
                self.winner = 'red'
                messages_log.append("🎉 Team **RED** has found all their agents! They win!")
            elif self.scores['blue'] == 0:
                self.game_over = True
                self.winner = 'blue'
                messages_log.append("🎉 Team **BLUE** has found all their agents! They win!")
            
            return color
        return None

class LLMAgent:
    def __init__(self, client: Groq, model: str):
        self.client = client
        self.model = model

    def get_response(self, prompt: str):
        try:
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model
            )
            return response.choices[0].message.content
        except Exception as e:
            st.error(f"API Error: {e}")
            return ""

class SpymasterAgent(LLMAgent):
    def __init__(self, client: Groq, team_color: str, model: str):
        super().__init__(client, model)
        self.team_color = team_color
        
    def generate_clue(self, game_state: GameState):
        my_words = [w for w, c in game_state.board.items() if c == self.team_color and not game_state.revealed_cards[w]]
        opponent_color = 'blue' if self.team_color == 'red' else 'red'
        opponent_words = [w for w, c in game_state.board.items() if c == opponent_color and not game_state.revealed_cards[w]]
        neutral_words = [w for w, c in game_state.board.items() if c == 'neutral' and not game_state.revealed_cards[w]]
        assassin_word = [w for w, c in game_state.board.items() if c == 'assassin' and not game_state.revealed_cards[w]][0]

        prompt = f"""
        You are the Spymaster for the {self.team_color.upper()} team in a game of Codenames. You will be provided with the current state of the board, including your team's words, the opponent's words, neutral words, and the assassin word. Carefully analyze the board state.
        Your goal is to give a one-word clue and a number to get your team's Operative to guess your team's words.

        RULES:
        1. The clue must be a single word.
        2. The number indicates how many of your team's words on the board relate to the clue.
        3. The clue cannot be any of the words currently on the board.
        4. Do not give clues that might lead your Operative to the assassin word.
        5. Adhere to the response format strictly without outputting anything else.
        CURRENT BOARD STATE:
        - Your Team's Words ({self.team_color.upper()}): {', '.join(my_words)}
        - Opponent's Words: {', '.join(opponent_words)}
        - Neutral Words: {', '.join(neutral_words)}
        - Assassin Word: {assassin_word}

        Your task: Analyze your team's words and provide a creative and effective clue to help your Operative guess your team words from the board.
        Respond ONLY in JSON format as follows:
        {{
        "clue": "[your_clue]",
        "number": [your_number],
        "reasoning": "[your_reasoning]"
        }}
        """
        
        output = self.get_response(prompt)
        try:
            json_start = output.find('{')
            json_end = output.rfind('}') + 1
            if json_start == -1 or json_end == 0: raise ValueError("No JSON object found")
            json_str = output[json_start:json_end]
            response_json = json.loads(json_str)
            return response_json['clue'], response_json['number'], response_json['reasoning']
        except Exception as e:
            return "pass", 1, f"Error parsing JSON: {e}"

class OperativeAgent(LLMAgent):
    def __init__(self, client: Groq, team_color: str, model: str):
        super().__init__(client, model)
        self.team_color = team_color

    def make_guesses(self, clue: str, number: int, game_state: GameState):
        available_words = game_state.get_unrevealed_words()
        prompt = f"""
        You are the Operative for the {self.team_color.upper()} team in a game of Codenames. You have received a clue from your Spymaster: "{clue}" (#{number}). Analyze the clue and the current board state carefully.
        Your task is to guess the words on the board that relate to this clue. You can make up to {number} guesses. Remember, if you guess a word that belongs to the opposing team, a neutral word, or the assassin word, your turn ends immediately. So choose your guesses with high confidence in the order you want to make them, and you can stop guessing at any number less than {number} if you feel unsure.

        CURRENT BOARD STATE:
        - Available Words: {', '.join(available_words)}

        Your task: Analyze the clue and make your guesses.
        Respond ONLY in JSON format as follows:
        {{
        "guesses": ["[your_first_guess]", "[your_second_guess]", ...],
        "reasoning": "[your_reasoning]"
        }}
        """
        
        output = self.get_response(prompt)
        try:
            json_start = output.find('{')
            json_end = output.rfind('}') + 1
            if json_start == -1 or json_end == 0: raise ValueError("No JSON object found")
            json_str = output[json_start:json_end]
            response_json = json.loads(json_str)
            return response_json['guesses'], response_json['reasoning']
        except Exception as e:
            return [], f"Error parsing JSON: {e}"

# --- Streamlit UI ---

st.title("🕵️ Codenames: LLM vs LLM Edition")
st.markdown("Watch two AI teams, each with a Spymaster and an Operative, battle for word supremacy. Configure the settings and start a new game!")

# --- Sidebar for Configuration ---
with st.sidebar:
    st.header("⚙️ Game Configuration")
    
    api_key_input = st.text_input(
        "Enter your Groq API Key", 
        type="password", 
        help="Get your key from https://console.groq.com/keys"
    )

    model_options = ['openai/gpt-oss-20b', 'llama-3.3-70b-versatile','qwen/qwen3-32b']
    
    st.subheader("🔴 Red Team Models")
    red_spymaster_model = st.selectbox("Red Spymaster", model_options, index=1)
    red_operative_model = st.selectbox("Red Operative", model_options, index=0)

    st.subheader("🔵 Blue Team Models")
    blue_spymaster_model = st.selectbox("Blue Spymaster", model_options, index=1)
    blue_operative_model = st.selectbox("Blue Operative", model_options, index=0)

    st.subheader("📝 Custom Word Pool")
    word_pool_input = st.text_area(
        "Enter 25+ comma-separated words",
        value=DEFAULT_WORDS,
        height=200,
        help="Provide at least 25 words for the game board, separated by commas."
    )

    if st.button("🚀 Start New Game"):
        if not api_key_input:
            st.sidebar.error("Please enter a Groq API key to start.")
        else:
            custom_words = [word.strip() for word in word_pool_input.split(',') if word.strip()]
            if len(custom_words) < 25:
                st.sidebar.error(f"Please provide at least 25 words. You entered {len(custom_words)}.")
            else:
                st.session_state.client = Groq(api_key=api_key_input)
                game_board = create_game_board(custom_words[:25])
                st.session_state.game_state = GameState(game_board)
                
                st.session_state.agents = {
                    'red': {
                        'spymaster': SpymasterAgent(st.session_state.client, 'red', red_spymaster_model),
                        'operative': OperativeAgent(st.session_state.client, 'red', red_operative_model)
                    },
                    'blue': {
                        'spymaster': SpymasterAgent(st.session_state.client, 'blue', blue_spymaster_model),
                        'operative': OperativeAgent(st.session_state.client, 'blue', blue_operative_model)
                    }
                }
                st.session_state.messages = ["A new game has started! Red team goes first."]
                st.session_state.game_started = True
                st.rerun()
    st.divider()
    st.toggle("Show Word Assignments (Spoilers)", key='show_spoilers')


def display_board(game_state):
    board_words = list(game_state.board.keys())
    st.markdown("""
    <style>
    .card { display: flex; justify-content: center; align-items: center; height: 60px; border: 1px solid #444; border-radius: 7px; margin: 5px; padding: 5px; font-weight: bold; font-size: 14px; text-align: center; color: white; }
    .unrevealed { background-color: #A9A9A9; }
    .red { background-color: #C04040; }
    .blue { background-color: #4060C0; }
    .neutral { background-color: #D2B48C; color: black;}
    .assassin { background-color: #222222; }
    </style>
    """, unsafe_allow_html=True)

    for i in range(0, 25, 5):
        cols = st.columns(5)
        for j in range(5):
            word = board_words[i+j]
            if game_state.revealed_cards[word]:
                color = game_state.board[word]
                cols[j].markdown(f'<div class="card {color}">{word.upper()}</div>', unsafe_allow_html=True)
            else:
                cols[j].markdown(f'<div class="card unrevealed">{word}</div>', unsafe_allow_html=True)

if 'game_started' not in st.session_state:
    st.session_state.game_started = False

if not st.session_state.game_started:
    st.info("Please configure the game and click 'Start New Game' in the sidebar.")
else:
    game_state = st.session_state.game_state
    
    col1, col2, col3 = st.columns(3)
    col1.metric("🔴 Red Remaining", game_state.scores['red'])
    col2.metric("🔵 Blue Remaining", game_state.scores['blue'])
    col3.markdown(f"### Turn: **{game_state.current_turn.upper()}**")
    
    st.divider()
    display_board(game_state)
    if st.session_state.get('show_spoilers', False):
        with st.expander("🤫 **Spoiler: Word Assignments**", expanded=True):
            # Organize words by color
            red_words = [f"🔴 {w}" for w, c in game_state.board.items() if c == 'red']
            blue_words = [f"🔵 {w}" for w, c in game_state.board.items() if c == 'blue']
            neutral_words = [f"⚪ {w}" for w, c in game_state.board.items() if c == 'neutral']
            assassin_word = [f"💀 {w}" for w, c in game_state.board.items() if c == 'assassin'][0]

            # Display in columns for a clean look
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("##### Red Team")
                st.write("\n".join(red_words))
            with col2:
                st.markdown("##### Blue Team")
                st.write("\n".join(blue_words))
            with col3:
                st.markdown("##### Neutral & Assassin")
                st.write("\n".join(neutral_words))
                st.write(assassin_word)
    st.divider()

    st.subheader("📜 Game Log")
    for message in st.session_state.messages:
        if "Spymaster" in message:
            st.chat_message("user", avatar="🕵️").markdown(message)
        elif "Operative" in message:
            st.chat_message("user", avatar="🤖").markdown(message)
        else:
            st.info(message)

    if not game_state.game_over:
        if st.button("▶️ Play Next Move"):
            current_team_color = game_state.current_turn
            spymaster = st.session_state.agents[current_team_color]['spymaster']
            operative = st.session_state.agents[current_team_color]['operative']
            
            with st.spinner(f"{current_team_color.upper()} Spymaster is thinking..."):
                clue, number, sm_reasoning = spymaster.generate_clue(game_state)
            st.session_state.messages.append(f"**{current_team_color.upper()} Spymaster** gives the clue: **'{clue}'** for **{number}**.\n\n*Reasoning: {sm_reasoning}*")

            with st.spinner(f"{current_team_color.upper()} Operative is thinking..."):
                guesses, op_reasoning = operative.make_guesses(clue, number, game_state)
            st.session_state.messages.append(f"**{current_team_color.upper()} Operative** intends to guess: **{guesses}**.\n\n*Reasoning: {op_reasoning}*")
            
            for i, word in enumerate(guesses):
                if i >= number: break
                if word not in game_state.get_unrevealed_words():
                    st.session_state.messages.append(f"Operative tried to guess an invalid word: '{word}'. Turn ends.")
                    break
                
                revealed_color = game_state.update_state(word, st.session_state.messages)
                
                if game_state.game_over or revealed_color != current_team_color:
                    if not game_state.game_over: st.session_state.messages.append("Incorrect guess! Turn ends.")
                    break
            
            if not game_state.game_over:
                game_state.current_turn = 'blue' if current_team_color == 'red' else 'red'
            
            st.rerun()

    else:
        st.success(f"🏆 The winner is Team {game_state.winner.upper()}! 🏆")
        st.balloons()
import random
from collections import defaultdict
import streamlit as st

st.set_page_config(page_title="Rock-Paper-Scissors Arena", page_icon="🪨", layout="centered")

MOVES = ["Rock", "Paper", "Scissors"]
BEATS = {"Rock": "Paper", "Paper": "Scissors", "Scissors": "Rock"}
ICONS = {"Rock": "🪨", "Paper": "📄", "Scissors": "✂️"}


def init_state():
    if "mode" not in st.session_state:
        st.session_state.mode = "🤖 vs AI"
    if "match_format" not in st.session_state:
        st.session_state.match_format = "Endless"
    if "p1_name" not in st.session_state:
        st.session_state.p1_name = "Player 1"
    if "p2_name" not in st.session_state:
        st.session_state.p2_name = "Player 2"

    # AI state
    if "transitions" not in st.session_state:
        st.session_state.transitions = defaultdict(lambda: {"Rock": 0, "Paper": 0, "Scissors": 0})
    if "last_move" not in st.session_state:
        st.session_state.last_move = None

    # Friend (Pass & Play) state
    if "p1_pending_move" not in st.session_state:
        st.session_state.p1_pending_move = None

    # Shared match state
    if "scores" not in st.session_state:
        st.session_state.scores = {"P1": 0, "P2": 0, "Draw": 0}
    if "streak" not in st.session_state:
        st.session_state.streak = {"holder": None, "count": 0}
    if "last_round" not in st.session_state:
        st.session_state.last_round = None
    if "history" not in st.session_state:
        st.session_state.history = []
    if "match_over" not in st.session_state:
        st.session_state.match_over = False


def reset_match(keep_ai_memory=True):
    st.session_state.scores = {"P1": 0, "P2": 0, "Draw": 0}
    st.session_state.streak = {"holder": None, "count": 0}
    st.session_state.last_round = None
    st.session_state.history = []
    st.session_state.p1_pending_move = None
    st.session_state.match_over = False
    if not keep_ai_memory:
        st.session_state.transitions = defaultdict(lambda: {"Rock": 0, "Paper": 0, "Scissors": 0})
        st.session_state.last_move = None


def target_wins():
    if st.session_state.match_format == "Best of 3":
        return 2
    if st.session_state.match_format == "Best of 5":
        return 3
    return None


def ai_choose_move():
    last = st.session_state.last_move
    if last is None:
        return random.choice(MOVES), "Random (Round 1)"

    counts = st.session_state.transitions[last]
    if sum(counts.values()) == 0:
        return random.choice(MOVES), "Random (learning your pattern)"

    predicted_player_move = max(counts, key=counts.get)
    ai_move = BEATS[predicted_player_move]
    return ai_move, f"Predicted {predicted_player_move} after {last}"


def resolve_round(p1_move, p2_move, p1_label, p2_label, note=""):
    if p1_move == p2_move:
        winner_key = "Draw"
        winner_label = "Draw"
        st.session_state.streak = {"holder": None, "count": 0}
    elif BEATS[p1_move] == p2_move:
        winner_key = "P2"
        winner_label = p2_label
        if st.session_state.streak["holder"] == p2_label:
            st.session_state.streak["count"] += 1
        else:
            st.session_state.streak = {"holder": p2_label, "count": 1}
    else:
        winner_key = "P1"
        winner_label = p1_label
        if st.session_state.streak["holder"] == p1_label:
            st.session_state.streak["count"] += 1
        else:
            st.session_state.streak = {"holder": p1_label, "count": 1}

    st.session_state.scores[winner_key] += 1
    st.session_state.last_round = {
        "p1_label": p1_label,
        "p2_label": p2_label,
        "p1_move": p1_move,
        "p2_move": p2_move,
        "winner": winner_label,
        "note": note,
    }
    st.session_state.history.insert(0, {
        p1_label: f"{ICONS[p1_move]} {p1_move}",
        p2_label: f"{ICONS[p2_move]} {p2_move}",
        "Winner": winner_label,
        "Details": note if note else "—",
    })

    goal = target_wins()
    if goal and (st.session_state.scores["P1"] >= goal or st.session_state.scores["P2"] >= goal):
        st.session_state.match_over = True


def play_ai_round(player_move):
    if st.session_state.match_over:
        return
    ai_move, reason = ai_choose_move()
    if st.session_state.last_move is not None:
        st.session_state.transitions[st.session_state.last_move][player_move] += 1
    st.session_state.last_move = player_move
    resolve_round(player_move, ai_move, "You", "AI", note=reason)


def pick_friend_move(move):
    if st.session_state.match_over:
        return
    if st.session_state.p1_pending_move is None:
        st.session_state.p1_pending_move = move
    else:
        p1_move = st.session_state.p1_pending_move
        st.session_state.p1_pending_move = None
        resolve_round(
            p1_move,
            move,
            st.session_state.p1_name or "Player 1",
            st.session_state.p2_name or "Player 2",
        )


init_state()

st.title("🪨📄✂️ Rock-Paper-Scissors Arena")

# Mode & Match Format Controls
c_mode, c_format = st.columns([1.2, 1])
with c_mode:
    new_mode = st.segmented_control(
        "Game Mode",
        ["🤖 vs AI", "👥 vs Friend"],
        default=st.session_state.mode,
    )
    if new_mode and new_mode != st.session_state.mode:
        st.session_state.mode = new_mode
        reset_match(keep_ai_memory=True)
        st.rerun()

with c_format:
    new_format = st.selectbox(
        "Match Format",
        ["Endless", "Best of 3", "Best of 5"],
        index=["Endless", "Best of 3", "Best of 5"].index(st.session_state.match_format),
    )
    if new_format != st.session_state.match_format:
        st.session_state.match_format = new_format
        reset_match(keep_ai_memory=True)
        st.rerun()

is_friend_mode = st.session_state.mode == "👥 vs Friend"
p1_label = (st.session_state.p1_name or "Player 1") if is_friend_mode else "You"
p2_label = (st.session_state.p2_name or "Player 2") if is_friend_mode else "AI"

if is_friend_mode:
    with st.expander("✏️ Player Names", expanded=False):
        n1, n2 = st.columns(2)
        st.session_state.p1_name = n1.text_input("Player 1 Name", value=st.session_state.p1_name)
        st.session_state.p2_name = n2.text_input("Player 2 Name", value=st.session_state.p2_name)
        p1_label = st.session_state.p1_name or "Player 1"
        p2_label = st.session_state.p2_name or "Player 2"
else:
    st.caption("The AI tracks your move patterns and tries to counter your next play.")

# Match Over Banner
if st.session_state.match_over:
    goal = target_wins()
    champ = p1_label if st.session_state.scores["P1"] >= goal else p2_label
    st.balloons()
    st.success(f"🏆 **{champ} wins the {st.session_state.match_format} match!**")
    if st.button("🔄 Play Next Match", use_container_width=True, type="primary"):
        reset_match(keep_ai_memory=True)
        st.rerun()
else:
    # Turn Prompt
    if is_friend_mode:
        if st.session_state.p1_pending_move is None:
            st.info(f"🤫 **{p1_label}'s turn** — pick your move (kept secret from {p2_label})!")
        else:
            st.warning(f"👀 **{p1_label} has locked in!** Now **{p2_label}**, pick your move!")

    # Move Buttons
    col1, col2, col3 = st.columns(3)
    handler = pick_friend_move if is_friend_mode else play_ai_round
    col1.button("🪨 Rock", use_container_width=True, on_click=handler, args=("Rock",))
    col2.button("📄 Paper", use_container_width=True, on_click=handler, args=("Paper",))
    col3.button("✂️ Scissors", use_container_width=True, on_click=handler, args=("Scissors",))

# Last Round Reveal Card
if st.session_state.last_round:
    lr = st.session_state.last_round
    with st.container(border=True):
        r1, r2, r3 = st.columns([2, 1, 2])
        r1.markdown(f"<div style='text-align:center'><b>{lr['p1_label']}</b><br><span style='font-size:2rem'>{ICONS[lr['p1_move']]}</span><br>{lr['p1_move']}</div>", unsafe_allow_html=True)
        r2.markdown("<div style='text-align:center; padding-top:1.2rem'><b>VS</b></div>", unsafe_allow_html=True)
        r3.markdown(f"<div style='text-align:center'><b>{lr['p2_label']}</b><br><span style='font-size:2rem'>{ICONS[lr['p2_move']]}</span><br>{lr['p2_move']}</div>", unsafe_allow_html=True)
        if lr["winner"] == "Draw":
            st.markdown("<div style='text-align:center; margin-top:0.5rem'>🤝 <b>It's a Draw!</b></div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='text-align:center; margin-top:0.5rem'>🎉 <b>{lr['winner']} wins this round!</b></div>", unsafe_allow_html=True)

# Scoreboard & Streak
st.divider()
s1, s2, s3, s4 = st.columns(4)
s1.metric(f"{p1_label} Wins", st.session_state.scores["P1"])
s2.metric(f"{p2_label} Wins", st.session_state.scores["P2"])
s3.metric("Draws", st.session_state.scores["Draw"])
streak_text = f"{st.session_state.streak['count']}🔥 ({st.session_state.streak['holder']})" if st.session_state.streak["count"] > 0 else "0"
s4.metric("Win Streak", streak_text)

# Recent Rounds History
if st.session_state.history:
    st.subheader("Recent Rounds")
    st.dataframe(st.session_state.history[:10], use_container_width=True, hide_index=True)

# Reset Controls
b1, b2 = st.columns(2)
if b1.button("🔄 Reset Match", use_container_width=True, key="reset_match_btn"):
    reset_match(keep_ai_memory=True)
    st.rerun()
if b2.button("🗑️ Reset All (incl. AI Memory)", use_container_width=True, key="reset_all_btn"):
    reset_match(keep_ai_memory=False)
    st.rerun()

if b2.button("🗑️ Reset All (incl. AI Memory)", use_container_width=True):
    reset_match(keep_ai_memory=False)
    st.rerun()
"""
plan_my_trip - Streamlit frontend
---------------------------------
Run from the project root (same folder as backend.py):

    streamlit run app.py

This file only talks to your backend through `run_travel_agent()`.
It does NOT modify backend.py.
"""

import uuid
from datetime import date, timedelta

import streamlit as st

# ------------------------------------------------------------------
# 1. Page config (must be the first Streamlit call)
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Plan My Trip",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# 2. Import the backend safely
#    backend.py checks .env keys and connects to PostgreSQL on import,
#    so any problem there is shown nicely instead of a raw traceback.
# ------------------------------------------------------------------
BACKEND_ERROR = None
try:
    from backend import run_travel_agent
except Exception as exc:  # noqa: BLE001
    run_travel_agent = None
    BACKEND_ERROR = str(exc)


# ------------------------------------------------------------------
# 3. Styling
# ------------------------------------------------------------------
def inject_css() -> None:
    st.markdown(
        """
        <style>
            .block-container { padding-top: 2rem; max-width: 1200px; }

            .hero {
                background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%);
                border-radius: 18px;
                padding: 28px 32px;
                margin-bottom: 1.2rem;
                color: white;
            }
            .hero h1 { margin: 0; font-size: 2.1rem; color: white; }
            .hero p  { margin: 6px 0 0 0; opacity: 0.92; font-size: 1.05rem; }

            div[data-testid="stMetric"] {
                background: rgba(128, 128, 128, 0.08);
                border: 1px solid rgba(128, 128, 128, 0.2);
                border-radius: 12px;
                padding: 12px 16px;
            }

            .stButton > button, .stFormSubmitButton > button {
                border-radius: 10px;
                font-weight: 600;
            }

            /* Stack nicely on small screens */
            @media (max-width: 640px) {
                .hero { padding: 20px; }
                .hero h1 { font-size: 1.5rem; }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------
# 4. Session state (conversation history lives here)
# ------------------------------------------------------------------
def init_session_state() -> None:
    defaults = {
        "thread_id": f"user_{uuid.uuid4().hex}",  # one thread per browser session
        "history": [],         # list of {"role": "user"|"assistant", "content": str}
        "last_result": None,   # latest dict returned by the backend
        "last_request": "",    # latest full prompt we sent (used for follow-ups)
        "last_meta": {},       # trip details for the metrics row
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_conversation() -> None:
    st.session_state.thread_id = f"user_{uuid.uuid4().hex}"
    st.session_state.history = []
    st.session_state.last_result = None
    st.session_state.last_request = ""
    st.session_state.last_meta = {}


# ------------------------------------------------------------------
# 5. Helpers: build the prompt & call the backend
# ------------------------------------------------------------------
def build_prompt(
    source: str,
    destination: str,
    start: date,
    end: date,
    travellers: int,
    budget: float,
    currency: str,
    preferences: list[str],
    notes: str,
) -> str:
    """Turn the form fields into one natural-language request for the agent."""
    days = (end - start).days + 1
    prefs = ", ".join(preferences) if preferences else "no specific preferences"

    prompt = (
        f"Plan a {days} days {destination} trip from {source}. "
        f"Travel dates: {start.strftime('%d %b %Y')} to {end.strftime('%d %b %Y')}. "
        f"Number of travellers: {travellers}. "
        f"Total budget: {currency} {budget:,.0f}. "
        f"Travel preferences: {prefs}."
    )
    if notes.strip():
        prompt += f" Additional notes: {notes.strip()}"
    return prompt


def call_agent(prompt: str) -> dict:
    """
    Call the existing LangGraph agent.
    Always returns a dict. On failure it contains an "error" key.
    """
    if run_travel_agent is None:
        return {"error": f"Backend could not be loaded:\n{BACKEND_ERROR}"}

    try:
        result = run_travel_agent(
            user_input=prompt,
            thread_id=st.session_state.thread_id,
        )
    except Exception as exc:  # noqa: BLE001
        return {"error": f"The travel agent failed: {exc}"}

    if not isinstance(result, dict) or not str(result.get("answer", "")).strip():
        return {"error": "The agent returned an empty response. Please try again."}

    return result


def clean(value) -> str:
    """Return displayable text, or a friendly placeholder."""
    text = str(value).strip() if value else ""
    return text if text else "_No data returned for this section._"


# ------------------------------------------------------------------
# 6. UI pieces
# ------------------------------------------------------------------
def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>✈️ Plan My Trip</h1>
            <p>Your AI travel planner: flights, hotels and a day-by-day itinerary in one place.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    with st.sidebar:
        st.header("🧭 Session")
        st.caption("Thread ID")
        st.code(st.session_state.thread_id, language=None)

        if st.button("🗑️ Start new trip", use_container_width=True):
            reset_conversation()
            st.rerun()

        st.divider()
        st.markdown(
            "**Tips**\n"
            "- Be specific with cities and dates.\n"
            "- Use the chat box after a plan is shown to refine it.\n"
            "- Live flight APIs may not return ticket prices."
        )

        if BACKEND_ERROR:
            st.divider()
            st.error("Backend not loaded")


def render_form():
    """Draw the trip form. Returns a dict when submitted and valid, else None."""
    today = date.today()

    with st.form("trip_form"):
        st.subheader("🗺️ Trip details")

        col1, col2 = st.columns(2)
        with col1:
            source = st.text_input("From (source city)", placeholder="e.g. Hyderabad")
        with col2:
            destination = st.text_input("To (destination)", placeholder="e.g. Bangkok")

        col3, col4, col5 = st.columns([2, 1, 1])
        with col3:
            dates = st.date_input(
                "Travel dates (start and end)",
                value=(today + timedelta(days=14), today + timedelta(days=20)),
                min_value=today,
            )
        with col4:
            travellers = st.number_input("Travellers", min_value=1, max_value=20, value=2, step=1)
        with col5:
            currency = st.selectbox("Currency", ["INR", "USD", "EUR", "GBP", "BDT", "THB"])

        budget = st.number_input(
            f"Total budget ({currency})",
            min_value=0,
            value=100000,
            step=5000,
        )

        preferences = st.multiselect(
            "Travel preferences",
            [
                "Adventure", "Relaxation", "Culture & History", "Food & Nightlife",
                "Nature & Wildlife", "Shopping", "Budget-friendly", "Luxury",
                "Family-friendly", "Romantic",
            ],
        )

        notes = st.text_area(
            "Anything else? (optional)",
            placeholder="e.g. vegetarian food, avoid early flights, need a hotel near the beach...",
            height=80,
        )

        submitted = st.form_submit_button("🚀 Plan My Trip", use_container_width=True, type="primary")

    if not submitted:
        return None

    # ---- Validation ----
    if not source.strip() or not destination.strip():
        st.warning("Please enter both a source city and a destination.")
        return None

    if not (isinstance(dates, (tuple, list)) and len(dates) == 2):
        st.warning("Please pick both a start date and an end date.")
        return None

    start, end = dates
    if end < start:
        st.warning("The end date must be after the start date.")
        return None

    return {
        "source": source.strip(),
        "destination": destination.strip(),
        "start": start,
        "end": end,
        "travellers": int(travellers),
        "budget": float(budget),
        "currency": currency,
        "preferences": preferences,
        "notes": notes,
    }


def render_results() -> None:
    result = st.session_state.last_result
    if not result:
        return

    meta = st.session_state.last_meta

    # ---- Summary metrics ----
    if meta:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Route", f"{meta['source']} → {meta['destination']}")
        m2.metric("Duration", f"{meta['days']} days")
        m3.metric("Travellers", meta["travellers"])
        m4.metric("Budget", f"{meta['currency']} {meta['budget']:,.0f}")

    st.write("")

    tab_plan, tab_flights, tab_hotels, tab_itinerary, tab_debug = st.tabs(
        ["📋 Full Plan", "✈️ Flights", "🏨 Hotels", "📅 Day-wise Itinerary", "🛠️ Details"]
    )

    with tab_plan:
        st.markdown(clean(result.get("answer")))
        st.download_button(
            "⬇️ Download plan (.md)",
            data=str(result.get("answer", "")),
            file_name="my_trip_plan.md",
            mime="text/markdown",
        )

    with tab_flights:
        st.markdown(clean(result.get("flight_results")))

    with tab_hotels:
        st.markdown(clean(result.get("hotel_results")))

    with tab_itinerary:
        st.markdown(clean(result.get("itinerary")))

    with tab_debug:
        st.write(f"**Thread ID:** `{result.get('thread_id', st.session_state.thread_id)}`")
        st.write(f"**LLM / agent steps:** {result.get('llm_calls', 0)}")
        with st.expander("Prompt sent to the agent"):
            st.write(st.session_state.last_request)


def render_chat_history() -> None:
    if not st.session_state.history:
        return

    st.subheader("💬 Conversation")
    for message in st.session_state.history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# ------------------------------------------------------------------
# 7. Running the agent (with loading spinner)
# ------------------------------------------------------------------
def run_and_store(prompt: str, display_text: str) -> None:
    """Send prompt to backend, show a spinner, and save everything in session state."""
    st.session_state.history.append({"role": "user", "content": display_text})

    with st.spinner("🤖 Searching flights, finding hotels and building your itinerary... (this can take a minute)"):
        result = call_agent(prompt)

    if "error" in result:
        st.session_state.history.append(
            {"role": "assistant", "content": f"⚠️ {result['error']}"}
        )
        st.error(result["error"])
        return

    st.session_state.last_result = result
    st.session_state.last_request = prompt
    st.session_state.history.append({"role": "assistant", "content": result["answer"]})


# ------------------------------------------------------------------
# 8. Main app
# ------------------------------------------------------------------
def main() -> None:
    inject_css()
    init_session_state()
    render_header()
    render_sidebar()

    if BACKEND_ERROR:
        st.error(
            "Could not load `backend.py`. Check your `.env` file "
            "(GROQ_API_KEY, DATABASE_URL, Tavily key) and your database connection."
        )
        with st.expander("Technical details"):
            st.code(BACKEND_ERROR)
        st.stop()

    # ---- Form ----
    form_data = render_form()
    if form_data:
        prompt = build_prompt(**form_data)
        days = (form_data["end"] - form_data["start"]).days + 1

        st.session_state.last_meta = {**form_data, "days": days}
        display_text = (
            f"Plan a trip from **{form_data['source']}** to **{form_data['destination']}** "
            f"({form_data['start']:%d %b} – {form_data['end']:%d %b %Y}), "
            f"{form_data['travellers']} traveller(s), budget "
            f"{form_data['currency']} {form_data['budget']:,.0f}."
        )
        run_and_store(prompt, display_text)

    # ---- Results ----
    render_results()

    # ---- Conversation history ----
    render_chat_history()

    # ---- Follow-up chat box (only after a plan exists) ----
    if st.session_state.last_result:
        follow_up = st.chat_input("Want changes? e.g. 'Make it cheaper' or 'Add a day trip'")
        if follow_up:
            # The backend rebuilds the plan from one string each call,
            # so we include the original request for context.
            combined_prompt = (
                f"{st.session_state.last_request} "
                f"Update request from the user: {follow_up}"
            )
            run_and_store(combined_prompt, follow_up)
            st.rerun()


if __name__ == "__main__":
    main()

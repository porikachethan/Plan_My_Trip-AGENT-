<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/cb947f60-1e47-41a1-b609-58fa29fdc631" />

# ✈️ Plan My Trip — AI-Powered Travel Planning Agent

Plan My Trip is an AI-powered travel planning application built using **Python, LangGraph, and Large Language Models (LLMs)**. It uses multiple specialized agents to collect flight information, research hotels, generate personalized itineraries, and prepare a complete travel plan.

The project combines AI reasoning, external search tools, and PostgreSQL-based checkpointing to create a structured travel-planning workflow.

## 🚀 Features

- **Flight Search:** Fetches flight information using a custom flight search tool.
- **Hotel Research:** Uses Tavily Search to find relevant hotel information.
- **AI Itinerary Generation:** Generates practical, budget-aware travel itineraries using Groq LLM.
- **Final Travel Recommendations:** Combines flight results, hotel suggestions, itinerary, and estimated budget into one response.
- **Multi-Agent Architecture:** Uses LangGraph to coordinate specialized agents.
- **Persistent Checkpointing:** Uses PostgreSQL and LangGraph's PostgresSaver to store graph checkpoints.
- **Thread Management:** Supports unique thread IDs for separate travel-planning sessions.


## 🧠 Agent Workflow

The application follows a sequential multi-agent workflow:

1. **Flight Agent:** Receives the user's travel query and calls the flight search tool.
2. **Hotel Agent:** Uses Tavily to research hotels based on the user's travel requirements.
3. **Itinerary Agent:** Uses Groq LLM to generate a practical itinerary using the collected information.
4. **Final Response Agent:** Combines all results into a structured travel response.

![Plan My Trip Workflow]<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/5ce66c41-c89b-49c3-a3aa-cea508cf2636" />


## 🏗️ System Architecture

The backend is built using LangGraph and integrates external tools, an LLM, and PostgreSQL checkpointing.


### Architecture Components

| Component | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | User interface |
| Backend | Python | Application logic |
| Agent Orchestration | LangGraph | Manages agent workflow |
| LLM | Groq | Itinerary and response generation |
| Flight Search | Custom Python Tool | Retrieves flight information |
| Hotel Search | Tavily | Hotel research |
| Database | PostgreSQL | Graph checkpoint storage |
| Database Integration | Psycopg | PostgreSQL connection |
| Configuration | Python Dotenv | Loads environment variables |

## 🛠️ Tech Stack

- Python
- LangGraph
- LangChain Core
- Groq API
- PostgreSQL
- Psycopg
- Tavily Search
- Streamlit
- Python Dotenv
- Certifi

## 📁 Project Structure

```text
plan_my_trip/
│
├── Tools/
│   ├── flight_tool.py
│   └── tavily_tool.py
│
├── backend.py
├── app.py
├── test.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/plan_my_trip.git
cd plan_my_trip
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
DATABASE_URL=your_postgresql_external_database_url
```

Add any flight API credentials required by `Tools/flight_tool.py` using the environment variable names expected by that file.

**Important:** Never upload your `.env` file or expose API keys on GitHub.

### 5. Run the backend

```bash
python test.py
```

### 6. Run the Streamlit frontend

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to use the application.

## 🔄 LangGraph State Management

The application uses a `TravelState` TypedDict to maintain information throughout the workflow.

The state includes:

- `messages` — conversation messages.
- `user_query` — original travel request.
- `flight_results` — collected flight information.
- `hotel_results` — collected hotel information.
- `itinerary` — generated travel itinerary.
- `llm_calls` — tracks the number of agent calls.

The `operator.add` reducer is used to append messages to the state.

## 🗄️ PostgreSQL Checkpointing

The application integrates LangGraph's `PostgresSaver` to persist graph checkpoints.

Each execution uses a `thread_id` to identify its conversation thread. A unique thread ID is generated when one is not provided.

## 📌 Example User Query

```text
Plan a 5-day trip from Delhi to Goa
for two people with a budget of ₹40,000.
Include flight options, hotels, and sightseeing.
```

The agent generates a structured response containing:

1. Trip Summary
2. Flight Information
3. Hotel Suggestions
4. Day-by-Day Itinerary
5. Estimated Budget
6. Final Recommendations

## ⚠️ Notes and Limitations

- Flight information depends on the flight data provider and API availability.
- Live flight search results may not include ticket prices.
- Hotel information is gathered through web search and should be verified before booking.
- Estimated budgets are AI-generated suggestions, not guaranteed booking prices.
- A working PostgreSQL database and valid API credentials are required.

## 🔮 Future Improvements

- Add a more interactive Streamlit frontend.
- Add real-time flight price comparison.
- Integrate hotel booking platforms.
- Add map-based sightseeing recommendations.
- Add user authentication and saved trips.
- Improve budget estimation and itinerary personalization.

## 👨‍💻 Author

**Porika Chethan**

AI Engineering | Generative AI | LangGraph | Agentic AI | Python

[GitHub](https://github.com/YOUR_USERNAME)

---

⭐ If you find this project interesting, consider giving the repository a star!

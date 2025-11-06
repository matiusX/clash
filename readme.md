# Clash Royale Assistant - Project Structure

## 📁 Directory Structure

```
clash-royale-assistant/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI server
│   └── agent.py             # LangChain agent
├── frontend/
│   ├── __init__.py
│   └── app.py               # Streamlit interface
├── .env                     # Environment variables
├── .env.example             # Example environment file
├── requirements.txt         # Python dependencies
├── README.md               # Project documentation
└── .gitignore              # Git ignore file
```

## 🚀 Setup Instructions

### 1. Clone or Create Project Directory

```bash
mkdir clash-royale-assistant
cd clash-royale-assistant
```

### 2. Create Directory Structure

```bash
mkdir backend frontend
touch backend/__init__.py backend/main.py backend/agent.py
touch frontend/__init__.py frontend/app.py
touch .env requirements.txt README.md
```

### 3. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Then edit `.env` with your actual keys:

```env
OPENAI_API_KEY=sk-your-actual-openai-key
CLASH_KEY=your-actual-clash-royale-key
FASTAPI_BASE_URL=http://localhost:8000
```

**Getting API Keys:**
- **OpenAI**: https://platform.openai.com/api-keys
- **Clash Royale**: https://developer.clashroyale.com/#/register

### 5. Run the Application

You need to run **both** the FastAPI backend and Streamlit frontend in separate terminals:

**Terminal 1 - FastAPI Backend:**
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Streamlit Frontend:**
```bash
cd frontend
streamlit run app.py
```

The application will be available at:
- **Streamlit UI**: http://localhost:8501
- **FastAPI Docs**: http://localhost:8000/docs

## 🏗️ Architecture Overview

### System Flow

```
User Input (Streamlit)
    ↓
LangChain Agent (agent.py)
    ↓
Tool Selection & Execution
    ↓
FastAPI Gateway (main.py)
    ↓
Clash Royale API
    ↓
Response Stream back to User
```

### Components

#### 1. **FastAPI Backend** (`backend/main.py`)
- Serves as API gateway to Clash Royale API
- Handles authentication with CLASH_KEY
- Provides clean REST endpoints
- Manages error handling and rate limiting

**Key Endpoints:**
- `/player/{tag}` - Get player info
- `/player/{tag}/battlelog` - Get battle history
- `/player/{tag}/upcomingchests` - Get chest cycle
- `/clan/{tag}` - Get clan info
- `/clans/search` - Search clans
- `/cards` - Get all cards
- `/challenges` - Get current tournaments

#### 2. **LangChain Agent** (`backend/agent.py`)
- Manages conversation flow
- Routes queries to appropriate tools
- Provides streaming responses
- Maintains chat history context

**Tools Available:**
- `get_player_info` - Player statistics
- `get_player_battles` - Battle history
- `get_player_chests` - Upcoming chests
- `get_clan_info` - Clan details
- `get_clan_members` - Member list
- `search_clans` - Clan search
- `get_all_cards` - Card information
- `get_challenges` - Active tournaments

#### 3. **Streamlit Frontend** (`frontend/app.py`)
- User-friendly chat interface
- Real-time streaming responses
- Example queries for quick start
- Model configuration options
- Chat history management

## 🧪 Testing

### Test FastAPI Backend

```bash
# Health check
curl http://localhost:8000/health

# Test player endpoint (replace with real tag)
curl http://localhost:8000/player/%232PP

# View interactive docs
open http://localhost:8000/docs
```

### Test Complete Flow

1. Start both servers
2. Open Streamlit UI
3. Try example queries from sidebar
4. Example: "Show me info for player #2PP"

## 📝 Example Queries

**Player Information:**
- "Show me stats for player #2PP"
- "What's my trophy count? My tag is #ABC123"
- "Get battle history for #2PP"

**Clan Queries:**
- "Search for clans named 'Warriors'"
- "Show me clan #2PP info"
- "Find clans with at least 40 members"

**General Queries:**
- "List all legendary cards"
- "What challenges are active?"
- "Show me upcoming chests for #2PP"

## 🔧 Configuration Options

### Model Selection
Change in Streamlit sidebar or set default in `.env`:
- `gpt-4o-mini` (fastest, cheapest)
- `gpt-4o` (balanced)
- `gpt-4-turbo` (most capable)

### Temperature
- 0.0 = Deterministic, factual
- 0.7 = Balanced (default)
- 1.0 = Creative, varied

## 🐛 Troubleshooting

### Common Issues

**1. "Connection refused" error**
- Ensure FastAPI server is running on port 8000
- Check `FASTAPI_BASE_URL` in .env

**2. "Invalid API key" error**
- Verify CLASH_KEY in .env
- Regenerate key at developer.clashroyale.com

**3. "Player not found" error**
- Ensure tag format is correct (#ABC or ABC)
- Verify tag exists in Clash Royale

**4. Streamlit won't start**
- Check if port 8501 is available
- Try: `streamlit run app.py --server.port 8502`

**5. Import errors**
- Ensure virtual environment is activated
- Reinstall: `pip install -r requirements.txt`

## 🚢 Production Deployment

### Local Run
1. run backend with this command:
```sh
uvicorn main:app --reload --app-dir backend
```

2. run frontend with this command:
```sh
streamlit run frontend/app.py
```

### Docker Support (Optional)

**Dockerfile for FastAPI:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Dockerfile for Streamlit:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY frontend/ .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

### Environment Variables for Production
- Use secrets management (AWS Secrets Manager, etc.)
- Never commit .env to version control
- Use environment-specific configs

## 📚 Additional Resources

- [Clash Royale API Docs](https://developer.clashroyale.com/#/documentation)
- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)

## 📄 License

This project is for educational purposes. Respect Clash Royale API terms of service.

---

**Happy Coding! ⚔️**
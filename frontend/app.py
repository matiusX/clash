"""
Streamlit Chat Interface for Clash Royale Assistant
File: frontend/app.py
"""
import streamlit as st
import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from agent import create_agent
from langchain_core.messages import HumanMessage, AIMessage

# Page config
st.set_page_config(
    page_title="Clash Royale Assistant",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 0.5rem;
        margin-bottom: 2rem;
    }
    .example-query {
        background: #f0f2f6;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
        cursor: pointer;
        border: 1px solid #e0e0e0;
    }
    .example-query:hover {
        background: #e0e2e6;
    }
    
    /* Make ALL images controlled size */
    img {
        max-width: 150px !important;
        max-height: 150px !important;
        width: auto !important;
        height: auto !important;
        border-radius: 10px;
        object-fit: contain;
        display: inline-block;
        vertical-align: middle;
    }
    
    /* Specific targeting for chat message images */
    .stChatMessage img,
    .element-container img,
    [data-testid="stMarkdownContainer"] img,
    .stMarkdown img {
        max-width: 150px !important;
        max-height: 150px !important;
        width: auto !important;
        height: auto !important;
        border-radius: 10px;
        object-fit: contain;
    }
    
    /* Override any markdown image styles */
    .markdown-text-container img {
        max-width: 150px !important;
        max-height: 150px !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    st.session_state.agent = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Sidebar configuration
with st.sidebar:
    st.title("⚙️ Configuration")

    st.subheader("Model Settings")
    model_name = st.selectbox(
        "Model",
        ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
        index=0,
        help="Select the OpenAI model to use"
    )
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Higher values make output more random"
    )
    
    if st.button("🔄 Reset Agent"):
        st.session_state.agent = None
        st.success("Agent reset!")
    
    st.divider()
        # Add Tag Input Section
    st.subheader("🏷️ Enter Your Tag")
    user_tag = st.text_input(
        "Player/Clan Tag",
        placeholder="Enter tag (e.g., 2PP or #2PP)",
        help="Enter your player or clan tag (with or without #)",
        key="sidebar_tag_input"
    )
    
    # Clean and format the tag
    if user_tag:
        cleaned_tag = user_tag.strip().upper()
        if not cleaned_tag.startswith('#'):
            cleaned_tag = f"#{cleaned_tag}"
        st.success(f"✅ Using tag: **{cleaned_tag}**")
    else:
        cleaned_tag = "#2PP"  # Default tag
        st.info(f"ℹ️ Using default tag: **{cleaned_tag}**")
    
    # Store cleaned tag in session state
    st.session_state.current_tag = cleaned_tag
    
    st.divider()

    st.subheader("📝 Quick Actions")
    
    # Get current tag from session state
    current_tag = st.session_state.get('current_tag', '#2PP')
    
    examples = [
        f"Show me info for player {current_tag}",
        f"Get battle history for {current_tag}",
        f"Get upcoming chests for {current_tag}",
        "Search for clans named 'Legend'",
        f"Show me info about clan {current_tag}",
        f"Get members of clan {current_tag}",
        "List all cards in the game",
        "What challenges are currently active?",
    ]
    
    for example in examples:
        if st.button(example, key=f"example_{hash(example)}", use_container_width=True):
            st.session_state.example_query = example
    
    st.divider()
    
    st.subheader("💡 Tips")
    st.info(f"""
    - Current tag: **{cleaned_tag}**
    - Player/Clan tags can include or omit the # symbol
    - Ask about player stats, battles, chests
    - Search for clans by name
    - Get information about cards
    - Check current tournaments
    """)
    
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()

# Main content
st.markdown('<div class="main-header"><h1>⚔️ Clash Royale Assistant</h1><p>Ask me anything about Clash Royale players, clans, cards, and more!</p></div>', unsafe_allow_html=True)

# Initialize agent
if st.session_state.agent is None:
    with st.spinner("Initializing agent..."):
        st.session_state.agent = create_agent(
            model_name=model_name,
            temperature=temperature
        )

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle example query clicks
if "example_query" in st.session_state:
    query = st.session_state.example_query
    del st.session_state.example_query
    
    # Add to chat
    st.session_state.messages.append({"role": "user", "content": query})
    st.session_state.chat_history.append(HumanMessage(content=query))
    
    with st.chat_message("user"):
        st.markdown(query)
    
    # Get response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        async def process_stream():
            try:
                async for chunk in st.session_state.agent.astream(
                    query,
                    st.session_state.chat_history[:-1]  # Exclude current message
                ):
                    # Handle different chunk types from AgentExecutor
                    if "output" in chunk:
                        full_response = chunk["output"]
                        message_placeholder.markdown(full_response + "▌")
                    elif "actions" in chunk:
                        # Show tool usage
                        for action in chunk["actions"]:
                            st.info(f"🔍 Using tool: {action.tool}")
                    elif "steps" in chunk:
                        # Agent thinking steps
                        pass
                
                message_placeholder.markdown(full_response)
                
            except Exception as e:
                full_response = f"❌ Error: {str(e)}\n\nPlease check if the FastAPI server is running on http://localhost:8000"
                message_placeholder.markdown(full_response)
        
        # Run async function
        asyncio.run(process_stream())
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        st.session_state.chat_history.append(AIMessage(content=full_response))

# Chat input
if prompt := st.chat_input("Ask about players, clans, cards, or tournaments..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_history.append(HumanMessage(content=prompt))
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        async def process_stream():
            try:
                async for chunk in st.session_state.agent.astream(
                    prompt,
                    st.session_state.chat_history[:-1]  # Exclude current message
                ):
                    # Handle different chunk types
                    if "output" in chunk:
                        full_response = chunk["output"]
                        message_placeholder.markdown(full_response + "▌")
                    elif "actions" in chunk:
                        # Show tool usage
                        for action in chunk["actions"]:
                            with st.expander(f"🔍 Using tool: {action.tool}", expanded=False):
                                st.json(action.tool_input)
                    elif "steps" in chunk:
                        # Show intermediate steps if needed
                        pass
                
                message_placeholder.markdown(full_response)
                
            except Exception as e:
                full_response = f"❌ Error: {str(e)}\n\nPlease ensure:\n1. FastAPI server is running (http://localhost:8000)\n2. CLASH_KEY is set in .env\n3. OPENAI_API_KEY is set in .env"
                message_placeholder.markdown(full_response)
        
        # Run async function
        asyncio.run(process_stream())
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        st.session_state.chat_history.append(AIMessage(content=full_response))
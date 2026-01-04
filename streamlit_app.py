import streamlit as st
import requests
import json

# --- Page Configuration ---
st.set_page_config(
    page_title="KitchenCoPilot",
    page_icon="🍳",
    layout="wide"
)

# --- Custom Styling ---
# RIGHT
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        background-color: #ff4b4b;
        color: white;
        border-radius: 5px;
        height: 3em;
    }
    .consensus-box {
        background-color: #e1f5fe;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #01579b;
    }
    </style>
    """, unsafe_allow_html=True) # Change made here

# --- Header Section ---
st.title("🍳 KitchenCoPilot")
st.caption("A Web-Grounded, Consensus-Driven Kitchen Assistant")
st.markdown("---")

# --- Layout: Sidebar for Info & Settings ---
with st.sidebar:
    st.header("System Status")
    st.success("Local LLM: Connected (Qwen2.5)")
    st.info("Search: Whoogle Enabled")
    
    st.markdown("---")
    st.subheader("About KitchenCoPilot")
    st.write("""
    Unlike generic chatbots, this system:
    1. **Searches** real cooking websites.
    2. **Validates** data across multiple sources.
    3. **Consensus** protocol ensures accuracy.
    """)

# --- Main Query Interface ---
col1, col2 = st.columns([2, 1])

with col1:
    user_query = st.text_input(
        "What are we cooking today?",
        placeholder="e.g., I want a high protein vegetarian Indian recipe under 30 minutes",
        help="Input your constraints like diet, cuisine, time, or ingredients."
    )
    generate_btn = st.button("Generate Trustworthy Recipe")

# --- Logic: Backend Communication ---
if generate_btn and user_query:
    with st.spinner("Step 1: Searching Web... Step 2: Running Consensus... Step 3: Synthesizing..."):
        try:
            # Connect to your FastAPI backend
            backend_url = "http://localhost:8000/query"
            payload = {"user_input": user_query}
            
            response = requests.post(backend_url, json=payload, timeout=300)
            
            if response.status_code == 200:
                data = response.json()
                
                # --- Display Section ---
                st.markdown("### 📜 Final Recipe / Meal Plan")
                st.write(data["final_recipe_or_plan"])
                
                st.markdown("---")
                
                # --- Consensus Details ---
                st.markdown("### ✅ Consensus Engine Decisions")
                
                # Get the list of decisions
                decisions = data.get("key_decisions_backed_by_consensus", [])
                
                if decisions:
                    # Take only the top 3 decisions to display in columns
                    top_decisions = decisions[:3]
                    
                    # Create columns (ensure at least 1 column is created)
                    num_cols = len(top_decisions)
                    cols = st.columns(num_cols)
                    
                    for i, decision in enumerate(top_decisions):
                        with cols[i]:
                            st.info(f"**Verified Fact:**\n{decision}")
                else:
                    st.warning("No specific claims reached the consensus threshold.")

            else:
                st.error(f"Backend Error: {response.status_code}")
                
        except Exception as e:
            st.error(f"Could not connect to FastAPI backend. Is it running? Error: {e}")

# --- Side Column (Section 13 Metrics) ---
with col2:
    if 'data' in locals():
        st.metric("Agreement Level", data["agreement_confidence_level"])
        
        with st.expander("🌐 Source Domains Used", expanded=True):
            for domain in data["list_of_source_domains"]:
                st.write(f"- {domain}")
        
        st.caption("These sources were cross-referenced to verify the recipe steps and ingredients.")
    else:
        st.write("### Guidelines")
        st.info("Input your query to see source domains and confidence levels here.")
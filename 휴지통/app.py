import streamlit as st
import asyncio
import os
from langgraph.checkpoint.memory import MemorySaver
from agent_graph import AgentGraph
from agent_core import AgentCore # Still need this for scraping simple logic

# --- Page Config ---
st.set_page_config(page_title="Deep Job Analyzer (Multi-Agent)", page_icon="🕵️‍♂️", layout="wide")

# --- LangSmith Setup ---
if "LANGCHAIN_TRACING_V2" not in os.environ:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
if "LANGCHAIN_PROJECT" not in os.environ:
    os.environ["LANGCHAIN_PROJECT"] = "JobAnalyzer_MultiAgent"

# --- Session State ---
if 'step' not in st.session_state: st.session_state.step = 1
if 'job_list' not in st.session_state: st.session_state.job_list = []
if 'selected_job_idx' not in st.session_state: st.session_state.selected_job_idx = 0
if 'graph_agent' not in st.session_state: st.session_state.graph_agent = None
if 'scraper_agent' not in st.session_state: st.session_state.scraper_agent = None
# For Graph Memory
if 'thread_id' not in st.session_state: st.session_state.thread_id = "user_session_1"
# Cache analysis results separately to display them
if 'final_report' not in st.session_state: st.session_state.final_report = ""

# --- Sidebar ---
with st.sidebar:
    st.header("🔑 Settings")
    
    # Auto-load from environment
    env_upstage = os.environ.get("UPSTAGE_API_KEY", "")
    env_tavily = os.environ.get("TAVILY_API_KEY", "")
    env_langsmith = os.environ.get("LANGCHAIN_API_KEY", os.environ.get("LANGSMITH_API_KEY", ""))
    
    # helper to decide if we show text input or success message
    def get_key_input(label, env_val, key_type="password"):
        if env_val:
            st.success(f"{label} loaded from environment.")
            return env_val
        else:
            return st.text_input(label, type=key_type)

    upstage_key = get_key_input("Upstage API Key", env_upstage)
    tavily_key = get_key_input("Tavily API Key", env_tavily)
    langsmith_key = get_key_input("LangSmith API Key", env_langsmith)
    
    # Auto-initialize if keys are present (optional, but good for UX)
    # But let's keep the button for explicit start, or auto-start if valid.
    
    if st.button("Initialize System") or (upstage_key and tavily_key and not st.session_state.get('graph_agent')):
        if upstage_key and tavily_key:
            # Set Env for Tracing
            if langsmith_key:
                os.environ["LANGCHAIN_API_KEY"] = langsmith_key
            
            # Init Agents
            if not st.session_state.scraper_agent:
                st.session_state.scraper_agent = AgentCore(upstage_key, tavily_key)
            if not st.session_state.graph_agent:
                agent = AgentGraph(upstage_key, tavily_key)
                # Init Persistence (In-Memory for now due to Colab file lock issues with Streamlit, or use file)
                # Using MemorySaver for simplicity in demo
                from langgraph.checkpoint.memory import MemorySaver
                memory = MemorySaver()
                agent.graph = agent._build_graph().compile(checkpointer=memory)
                st.session_state.graph_agent = agent
            
            st.success("System Initialized! (LangSmith Tracing On)")
        else:
            st.error("Keys missing.")

# --- Main UI ---
st.title("🕵️‍♂️ Multi-Agent Job Analyzer")
st.markdown("Orchestrated by **LangGraph** | Traced by **LangSmith**")

if not st.session_state.graph_agent:
    st.info("👈 Please initialize.")
    st.stop()

# Step 1: Search
if st.session_state.step == 1:
    st.header("Step 1: Search Jobs")
    keyword = st.text_input("Job Keyword", "AI Agent 개발자")
    if st.button("Search"):
        with st.spinner("Scraping..."):
            jobs = asyncio.run(st.session_state.scraper_agent.search_jobs(keyword))
            st.session_state.job_list = jobs
            if jobs:
                st.session_state.step = 2
                st.rerun()
            else:
                st.error("No jobs.")

# Step 2: Select
elif st.session_state.step == 2:
    st.header("Step 2: Select Job")
    jobs = st.session_state.job_list
    opts = [f"{j.company} - {j.title}" for j in jobs]
    sel = st.selectbox("Select One", opts)
    idx = opts.index(sel)
    
    job = jobs[idx]
    st.write(job.content)
    
    if st.button("Analyze This Job"):
        st.session_state.selected_job_idx = idx
        st.session_state.step = 3
        st.rerun()

# Step 3: Run Graph
elif st.session_state.step == 3:
    st.header("Step 3: Multi-Agent Analysis")
    job = st.session_state.job_list[st.session_state.selected_job_idx]
    
    st.info(f"Analyzing **{job.company}** with Multi-Agent System...")
    
    if st.button("Start Workflow"):
        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        
        # Initial State
        initial_state = {
            "company_name": job.company,
            "job_detail": job.content,
            "company_analysis": "",
            "repo_url": "",
            "repo_analysis": "",
            "final_report": "",
            "messages": []
        }
        
        # Stream the graph execution
        status_text = st.empty()
        final_res = None
        
        # Use a container to show progress logs
        with st.status("Agent Workflow Progress", expanded=True) as status:
            # We iterate over events if we want, or just invoke
            # Since custom loop in streamlit is complex, we just ainvoke
            try:
                # 1. Company Analyst
                status_text.text("Agent: CompanyAnalyst working...")
                st.write("🏢 Analyzing Company & Solutions...")
                # To simulate streaming steps, we could run nodes manually or use .stream()
                # simplified: just run all
                
                final_res = asyncio.run(st.session_state.graph_agent.graph.ainvoke(initial_state, config))
                
                st.write("✅ Analysis Complete.")
                status.update(label="Workflow Finished", state="complete")
                
            except Exception as e:
                st.error(f"Workflow Error: {e}")
                st.stop()
        
        if final_res:
            st.session_state.final_report = final_res['final_report']
            st.session_state.step = 4
            st.rerun()

# Step 4: Report
elif st.session_state.step == 4:
    st.header("Step 4: Final Report")
    st.markdown(st.session_state.final_report)
    if st.button("Restart"):
        st.session_state.step = 1
        st.rerun()

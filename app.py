
import streamlit as st
from agent import build_agent, get_agent_response
from uuid import uuid4
import tempfile
import os
import hashlib
from resume_tools import build_resume_tool
from langgraph.checkpoint.memory import InMemorySaver
from pathlib import Path
from PIL import Image

# ==================================================
# PAGE CONFIGURATION
# ==================================================

favicon_path = Path(__file__).parent / "assets" / "favicon.png"

favicon = Image.open(favicon_path)

st.set_page_config(
    page_title="Job Finder AI",
    page_icon=favicon,
    layout="wide"
)
# st.image(favicon, width=64)
# ==================================================
# LOAD CUSTOM CSS
# ==================================================

def load_css():

    css_path = Path(__file__).parent / "assets" / "style.css"

    with open(css_path, encoding="utf-8") as file:

        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


load_css()

# =============================== WELCOME SCREEN FUNCTION 


def show_welcome_screen():

    st.markdown(
        """
<div class="welcome-section">
    <div class="welcome-icon">✦</div>
    <div class="welcome-title">
        Your next opportunity starts here.
    </div>
    <div class="welcome-subtitle">
        Discover jobs, understand your strengths
        and take the next step in your career.
    </div>
</div>
        """.strip(),
        unsafe_allow_html=True
    )

    selected_prompt = None

    suggestions = [
        (
            "🔍",
            "Discover Jobs",
            "Find opportunities matching your skills",
            "Help me find relevant job opportunities."
        ),
        (
            "📄",
            "Analyze Resume",
            "Understand your professional strengths",
            "Analyze my resume and summarize my professional strengths."
        ),
        (
            "🎯",
            "Smart Job Matching",
            "Find roles based on your resume",
            "Find suitable jobs based on my resume."
        ),
        (
            "🌐",
            "Remote Opportunities",
            "Explore remote job openings",
            "Help me find relevant remote job opportunities."
        )
    ]

    with st.container(key="welcome_cards"):

        for index, (icon, title, description, prompt) in enumerate(suggestions):

            if st.button(
                f"{icon}  **{title}**  \n{description}",
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                selected_prompt = prompt

    return selected_prompt




# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "memory" not in st.session_state:
    st.session_state.memory = InMemorySaver()

if "resume_tool" not in st.session_state:
    st.session_state.resume_tool = None
    st.session_state.current_view = "chat" if st.session_state.messages else "home"
    # Reprocess an existing upload after upgrading from the old app.
    st.session_state.resume_hash = None

if "agent" not in st.session_state:
    st.session_state.agent = build_agent(
        memory=st.session_state.memory
    )

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())

if "resume_hash" not in st.session_state:
    st.session_state.resume_hash = None

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

if "current_view" not in st.session_state:
    st.session_state.current_view = "chat" if st.session_state.messages else "home"


# ==================================================
# CONVERSATION RESET
# ==================================================

def reset_conversation(keep_resume=True):
    st.session_state.messages = []
    st.session_state.thread_id = str(uuid4())
    st.session_state.memory = InMemorySaver()
    st.session_state.current_view = "home"

    if not keep_resume:
        st.session_state.resume_hash = None
        st.session_state.resume_tool = None
        st.session_state.uploader_key += 1

    st.session_state.agent = build_agent(
        resume_tool=st.session_state.resume_tool,
        memory=st.session_state.memory
    )


# ==================================================
# APPLICATION HEADER
# ==================================================

with st.container(key="sticky_header"):
    header_col, back_col = st.columns([12, 1], vertical_alignment="center")

    with header_col:
        st.markdown(
            """
<div class="app-label">✦ INTELLIGENT CAREER ASSISTANT</div>
<div class="app-title">Job Finder AI Agent</div>
<div class="app-subtitle">Discover opportunities. Unlock your potential.</div>
            """.strip(),
            unsafe_allow_html=True
        )

    with back_col:
        with st.container(key="back_navigation"):
            if st.button("←", key="back_home_button", help="Back to Home",
                         use_container_width=True):
                reset_conversation(keep_resume=True)
                st.rerun()

    st.markdown('<hr class="app-divider">', unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================


with st.sidebar:

    # Sidebar branding
    st.markdown(
        """
    <div class="sidebar-brand-label">PERSONAL WORKSPACE</div>
    <div class="sidebar-title">Career Workspace</div>
    <div class="sidebar-subtitle">Your personal career assistant</div>
        """.strip(),
        unsafe_allow_html=True
    )

    # New Conversation: reset conversation and resume.
    if st.button(
        "＋ New Conversation",
        key="new_conversation",
        use_container_width=True
    ):
        reset_conversation(keep_resume=False)
        st.rerun()

    st.divider()

    # Profile section
    st.markdown(
        '<div class="sidebar-section-label">YOUR PROFILE</div>',
        unsafe_allow_html=True
    )

    upload_resume = st.file_uploader(
        "Upload your resume",
        type=["pdf"],
        key=f"resume_{st.session_state.uploader_key}"
    )

    # Resume processing
    if upload_resume is not None:

        resume_hash = hashlib.sha256(
            upload_resume.getvalue()
        ).hexdigest()

        if resume_hash != st.session_state.resume_hash:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:

                temp_file.write(upload_resume.getvalue())

                resume_path = temp_file.name

            try:

                with st.spinner("Processing your resume..."):

                    resume_tool = build_resume_tool(
                        resume_path
                    )

                    st.session_state.agent = build_agent(
                        resume_tool=resume_tool,
                        memory=st.session_state.memory
                    )

                    st.session_state.resume_tool = resume_tool
                    st.session_state.resume_hash = resume_hash

            finally:

                os.remove(resume_path)

    elif st.session_state.resume_hash is not None:

        st.session_state.agent = build_agent(
            memory=st.session_state.memory
        )

        st.session_state.resume_hash = None
        st.session_state.resume_tool = None

        st.info("Resume removed.")

    st.divider()

    # Resume status section
    st.markdown(
        '<div class="sidebar-section-label">RESUME STATUS</div>',
        unsafe_allow_html=True
    )

    if st.session_state.resume_hash is not None:

        st.success("✓ Resume processed successfully")

        st.markdown(
            """
<div class="resume-status-card">
    <div class="status-row">
        <span>Resume analysis</span>
        <span class="status-active">Ready</span>
    </div>
    <div class="status-row">
        <span>Smart job matching</span>
        <span class="status-active">Enabled</span>
    </div>
</div>
            """.strip(),
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            """
<div class="resume-status-card">
    <div class="status-row">
        <span>Resume analysis</span>
        <span class="status-inactive">Not ready</span>
    </div>
    <div class="status-row">
        <span>Smart job matching</span>
        <span class="status-inactive">Disabled</span>
    </div>
</div>
            """.strip(),
            unsafe_allow_html=True
        )

        st.caption(
            "Upload your resume to unlock personalized recommendations."
        )

    st.divider()

    # Sidebar footer
    st.markdown(
        """
    <div class="sidebar-footer">

    <div class="powered-label">POWERED BY</div>
    <div class="tech-stack">
        <span>Gemini</span>
        <span>LangChain</span>
        <span>RAG</span>
    </div>

    <div class="footer-divider"></div>

    <div class="developer-label">Designed & Developed by</div>
    <div class="developer-name">Dharmendra Kumar Prasad</div>
    <div class="developer-role">Software Engineer · AI Enthusiast</div>

    <a class="linkedin-link"
    href="https://www.linkedin.com/in/dharmendra-kumar-prasad-608358152/"
    target="_blank"
    rel="noopener noreferrer">
    <span class="linkedin-icon">in</span>
    Connect on LinkedIn ↗
    </a>

    <div class="app-version">Job Finder AI · Version 1.0.1</div>
    </div>
        """.strip().replace("\n\n", "\n"),
        unsafe_allow_html=True
    )

               

# ==================================================
# SCROLLABLE CHAT CONTAINER
# ==================================================

chat_container = st.container(
    height=550,
    border=False,
    key="chat_area"
)

selected_prompt = None

welcome_placeholder = None

with chat_container:

    # Show welcome screen when Home is active
    if st.session_state.current_view == "home":

        welcome_placeholder = st.empty()

        with welcome_placeholder.container():

            selected_prompt = show_welcome_screen()

    # Display previous messages
    else:

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])



# ==================================================
# CHAT INPUT
# ==================================================

with st.container(key="chat_input_area"):

    user_prompt = st.chat_input(
        "Ask me about jobs or your resume..."
    )

prompt = user_prompt or selected_prompt


# ==================================================
# PROCESS USER REQUEST
# ==================================================

if prompt:

    st.session_state.current_view = "chat"

    if welcome_placeholder is not None:
        welcome_placeholder.empty()

    # Store user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with chat_container:

        # Display user message
        with st.chat_message("user"):

            st.markdown(prompt)

        # Generate assistant response
        with st.chat_message("assistant"):

            with st.spinner("✨ Analyzing your request..."):

                response = get_agent_response(
                    agent=st.session_state.agent,
                    query=prompt,
                    thread_id=st.session_state.thread_id
                )

            st.markdown(response)

    # Store assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

"""
app.py
Streamlit frontend for the RCA Assistant.
Run with: streamlit run app.py
Make sure the FastAPI backend is running first (see backend/README or main.py).
"""

import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="RCA Assistant", page_icon="🛠️", layout="centered")

st.title("🛠️ Root Cause Analysis Assistant")
st.caption("An AI-powered coach for 5 Whys and Fishbone (Ishikawa) root cause analysis")

# --- Session state setup ---
if "conversation" not in st.session_state:
    st.session_state.conversation = []
if "method" not in st.session_state:
    st.session_state.method = None
if "analysis_complete" not in st.session_state:
    st.session_state.analysis_complete = False

# --- Method selection (only before analysis starts) ---
if st.session_state.method is None:
    st.subheader("Step 1: Choose your RCA method")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**5 Whys**\n\nBest for a single, fairly linear problem with one main cause path.")
        if st.button("Start 5 Whys analysis", use_container_width=True):
            st.session_state.method = "5 Whys"
            st.session_state.conversation.append(
                {"role": "assistant", "content": "Let's get started. Please describe the problem or defect you're investigating."}
            )
            st.rerun()
    with col2:
        st.markdown("**Fishbone (Ishikawa)**\n\nBest for complex problems with multiple possible contributing factors.")
        if st.button("Start Fishbone analysis", use_container_width=True):
            st.session_state.method = "Fishbone"
            st.session_state.conversation.append(
                {"role": "assistant", "content": "Let's get started. Please describe the problem or defect you're investigating."}
            )
            st.rerun()

else:
    st.subheader(f"Method: {st.session_state.method}")

    # --- Display conversation ---
    for msg in st.session_state.conversation:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # --- Chat input ---
    if not st.session_state.analysis_complete:
        user_input = st.chat_input("Type your response...")
        if user_input:
            st.session_state.conversation.append({"role": "user", "content": user_input})

            with st.spinner("Thinking..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/chat",
                        json={
                            "conversation": st.session_state.conversation,
                            "method": st.session_state.method,
                        },
                        timeout=60,
                    )
                    resp.raise_for_status()
                    reply = resp.json()["reply"]
                except Exception as e:
                    reply = f"⚠️ Error contacting backend: {e}"

            st.session_state.conversation.append({"role": "assistant", "content": reply})

            if "root cause" in reply.lower() and (
                "believe" in reply.lower() or "summary" in reply.lower()
            ):
                st.session_state.analysis_complete = True

            st.rerun()

    # --- Manual "mark complete" fallback + report generation ---
    st.divider()
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        if not st.session_state.analysis_complete:
            if st.button("Mark analysis as complete"):
                st.session_state.analysis_complete = True
                st.rerun()

    with col_b:
        if st.session_state.analysis_complete:
            if st.button("📄 Generate PDF report"):
                with st.spinner("Building report..."):
                    try:
                        resp = requests.post(
                            f"{BACKEND_URL}/generate-report",
                            json={"conversation": st.session_state.conversation},
                            timeout=60,
                        )
                        resp.raise_for_status()
                        data = resp.json()
                        st.session_state.pdf_path = data["pdf_path"]
                        st.session_state.summary = data["summary"]
                        st.success("Report generated!")
                    except Exception as e:
                        st.error(f"Error generating report: {e}")

    with col_c:
        if st.button("🔄 Start over"):
            st.session_state.conversation = []
            st.session_state.method = None
            st.session_state.analysis_complete = False
            st.rerun()

    # --- Show download link if report exists ---
    if st.session_state.get("pdf_path"):
        with open(st.session_state.pdf_path, "rb") as f:
            st.download_button(
                "⬇️ Download PDF Report",
                data=f,
                file_name="RCA_Report.pdf",
                mime="application/pdf",
            )
        with st.expander("View structured summary (JSON)"):
            st.json(st.session_state.summary)

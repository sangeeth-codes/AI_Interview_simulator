import streamlit as st
import requests, os, time
API_BASE = os.getenv("EVAL_API","http://localhost:8000")
st.set_page_config(page_title="AI/ML Interview Simulator", layout="wide")
st.title("AI/ML Interview Simulator — Prototype")
with st.sidebar:
    st.header("Create Session")
    name = st.text_input("Your name", "Candidate")
    skills = st.multiselect("Skills to test", ["Python","SQL","Machine Learning","Deep Learning","NLP","LangChain","Power BI","MLOps"], default=["Python","Machine Learning"])
    length = st.slider("Minutes", 5, 30, 15)
    if st.button("Start Session"):
        resp = requests.post(f"{API_BASE}/session", json={"user_name": name, "skills": skills, "length_minutes": length})
        if resp.status_code==200:
            session = resp.json()
            st.session_state['session_id'] = session['session_id']
            st.session_state['started_at'] = time.time()
            st.success("Session started!")
        else:
            st.error("Could not start session. Is backend running?")
if 'session_id' in st.session_state:
    sid = st.session_state['session_id']
    st.markdown("---")
    st.subheader("Interview in progress")
    ans = st.text_area("Your answer (type below)", height=200)
    if st.button("Submit Answer"):
        nq = requests.get(f"{API_BASE}/session/{sid}/next_question").json()
        if nq.get("done"):
            st.info("Session already complete.")
        else:
            q = nq["question"]
            qid = q["id"]
            presp = requests.post(f"{API_BASE}/session/{sid}/answer", json={"question_id": qid, "answer_text": ans})
            if presp.status_code==200:
                result = presp.json()["eval"]
                st.success(f"Scores — Correctness: {result['correctness_score']}/10, Depth: {result['depth_score']}/10")
                st.write("Feedback:")
                for c in result.get("comments",[]):
                    st.write("-", c)
                st.session_state['last_eval'] = result
                st.session_state['last_answered_q'] = qid
                st.experimental_rerun()
            else:
                st.error("Error submitting answer")
    else:
        nq = requests.get(f"{API_BASE}/session/{sid}/next_question").json()
        if nq.get("done"):
            st.success("Session complete! Fetching report...")
            rep = requests.get(f"{API_BASE}/session/{sid}/report").json()
            st.json(rep.get("report"))
        else:
            q = nq["question"]
            st.markdown(f"**Question {nq['index']}/{nq['total']} — ({q['skill']} | {q['difficulty']})**")
            st.write(q['text'])
            st.write("---")

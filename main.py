from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid, time, os
from .eval import evaluate_answer, load_questions, sample_questions

app = FastAPI(title="Interview Simulator - Evaluator API")

QUESTIONS = load_questions("data/questions.csv")
SESSIONS = {}

class CreateSessionRequest(BaseModel):
    user_name: str
    skills: Optional[list] = ["Python","Machine Learning"]
    length_minutes: Optional[int] = 15

class AnswerRequest(BaseModel):
    question_id: str
    answer_text: str

@app.post("/session")
def create_session(req: CreateSessionRequest):
    session_id = str(uuid.uuid4())
    qlist = sample_questions(QUESTIONS, req.skills, req.length_minutes)
    SESSIONS[session_id] = {"id": session_id, "user": req.user_name, "skills": req.skills,
                            "created_at": time.time(), "questions": qlist, "answers": [], "current": 0}
    return {"session_id": session_id, "question_count": len(qlist)}

@app.get("/session/{session_id}/next_question")
def next_question(session_id: str):
    s = SESSIONS.get(session_id)
    if not s: raise HTTPException(404, "session not found")
    idx = s["current"]
    if idx >= len(s["questions"]):
        return {"done": True}
    q = s["questions"][idx]
    return {"done": False, "question": q, "index": idx+1, "total": len(s["questions"])}

@app.post("/session/{session_id}/answer")
def post_answer(session_id: str, ans: AnswerRequest):
    s = SESSIONS.get(session_id)
    if not s: raise HTTPException(404, "session not found")
    q = next((x for x in s["questions"] if x["id"]==ans.question_id), None)
    if not q: raise HTTPException(400, "question not found in session")
    eval_result = evaluate_answer(q, ans.answer_text)
    s["answers"].append({"question_id": ans.question_id, "answer": ans.answer_text, "eval": eval_result})
    s["current"] += 1
    return {"eval": eval_result, "next_index": s["current"]}

@app.get("/session/{session_id}/report")
def get_report(session_id: str):
    s = SESSIONS.get(session_id)
    if not s: raise HTTPException(404, "session not found")
    total = len(s["answers"])
    if total==0:
        return {"report": {"message": "no answers yet"}}
    avg_correct = sum(a["eval"]["correctness_score"] for a in s["answers"])/total
    avg_depth = sum(a["eval"]["depth_score"] for a in s["answers"])/total
    avg_comm = sum(a["eval"]["communication_score"] for a in s["answers"])/total
    report = {"user": s["user"], "total_answered": total,
              "avg_correctness": round(avg_correct,2), "avg_depth": round(avg_depth,2),
              "avg_communication": round(avg_comm,2), "details": s["answers"]}
    return {"report": report}

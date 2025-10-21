import csv, random, os
def load_questions(path="data/questions.csv"):
    questions = []
    p = os.path.join(os.getcwd(), path)
    if not os.path.exists(p):
        return questions
    with open(p, newline='', encoding='utf-8') as f:
        rdr = csv.DictReader(f)
        for i,row in enumerate(rdr):
            questions.append({"id": row.get("id") or str(i), "skill": row.get("skill",""),
                              "difficulty": row.get("difficulty","medium"), "text": row.get("text",""),
                              "sample_answer": row.get("sample_answer","")})
    return questions

def sample_questions(questions, skills, length_minutes):
    count = max(5, int(length_minutes * 1.0))
    filtered = [q for q in questions if q["skill"] in skills]
    if not filtered:
        filtered = questions
    sampled = random.sample(filtered, min(count, len(filtered)))
    return sampled

def evaluate_answer(question, answer_text):
    keypoints = (question.get("sample_answer") or "").lower().split()
    ans = (answer_text or "").lower()
    match = sum(1 for k in set(keypoints) if k in ans)
    correctness = min(10, int( (match / max(1,len(keypoints))) * 10 ))
    depth = min(10, int(len(answer_text.split())/20))
    communication = min(10, max(3, 10 - int(len(answer_text.split())/50)))
    comments = []
    if correctness < 6:
        comments.append("Key points missing; be sure to mention: " + " ".join(keypoints[:5]))
    comments.append("Try adding an example or brief code snippet to demonstrate.")
    return {"correctness_score": correctness, "depth_score": depth, "communication_score": communication, "comments": comments}

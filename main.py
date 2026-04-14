from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re

def extract_tags(description: str):
    stop_words = {"a", "an", "the", "and", "or", "but", "is", "are", "to", "from", "with", "in", "on", "that", "this", "for", "of", "built", "utilizes", "that"}
    clean_text = re.sub(r'[^\w\s]', '', description.lower())
    
    tags = [word for word in clean_text.split() if word not in stop_words]
    return list(set(tags))[:5]




app=FastAPI()


agents_db = {
    "Exam Study Buddy": {
        "name": "Exam Study Buddy",
        "description": "Agentic tutoring assistant that utilizes RAG to process PDF notes.",
        "endpoint": "http://localhost:8000/study",
        "tags": ["agentic", "tutoring", "assistant", "rag", "process"]
    },
    "Roast Bot": {
        "name": "Roast Bot",
        "description": "Sarcastic conversational AI built with Streamlit and Gemini.",
        "endpoint": "http://localhost:8000/roast",
        "tags": ["sarcastic", "conversational", "ai", "streamlit", "gemini"]
    }
}

usage_logs = {
    "req_001": {
        "caller": "Roast Bot",
        "target": "Exam Study Buddy",
        "units": 10,
        "request_id": "req_001"
    }
}

class AgentInput(BaseModel):
    name: str
    description: str
    endpoint: str

class UsageInput(BaseModel):
    caller: str
    target: str
    units: int
    request_id: str


@app.post("/agents")
def agent_Registry(agent: AgentInput):
    agent_data=agent.model_dump()
    agent_data['tags']=extract_tags(agent.description)
    agents_db[agent.name]=agent_data
    return {"message": "Agent registered successfully", "agent": agents_db[agent.name]}

@app.get("/agents")
def agent_List():
    return list(agents_db.values())



@app.get("/search")
def agent_Search(q: str):
    results = []
    q_lower = q.lower()
    for agent in agents_db.values():
        if q_lower in agent["name"].lower() or q_lower in agent["description"].lower():
            results.append(agent)
    return results


@app.post("/usage")
def agent_usage(usage: UsageInput):
    if usage.request_id in usage_logs:
        return {"message": "Request ID already exists. Please use a unique request ID."}
    if usage.target not in agents_db:
        raise HTTPException(status_code=404, detail="Target agent not found")
    
    usage_logs[usage.request_id]=usage.model_dump()
    return {"message": "Usage logged successfully", "usage": usage_logs[usage.request_id]}






@app.get("/usage-summary")
def agent_usage_summary():
    summary={}
    for log in usage_logs.values():
        target=log['target']
        units=log['units']
        if target in summary:
            summary[target]+=units
        else:
            summary[target]=units
    return summary






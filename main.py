from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from database import init_db, get_dashboard_data, log_chat_query
from agent_rag import build_rag_agent

load_dotenv()

app = FastAPI(
    title="Greenwood International — School RAG API",
    description="FastAPI backend serving a LangGraph RAG Agent, RBAC, and SQLite Enterprise DB",
    version="1.0.0"
)

init_db()
vector_store, rag_app = build_rag_agent()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    question: str
    user_role: str
    category_filter: str = "All Categories"
    chat_history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    answer: str
    tool_used: str
    tool_output: str
    context_docs: List[Dict[str, Any]]

@app.get("/")
def health_check():
    return {"status": "online", "framework": "FastAPI + LangGraph RAG"}

@app.get("/vectors")
def get_vectors():
    all_records = list(vector_store.store.values())
    return {"records": all_records}

@app.get("/dashboard")
def get_dashboard():
    db = get_dashboard_data()
    return {
        "classes": db["classes"].to_dict(orient="records"),
        "teachers": db["teachers"].to_dict(orient="records"),
        "directors": db["directors"].to_dict(orient="records"),
        "finance": db["finance"].to_dict(orient="records"),
        "logs": db["logs"].to_dict(orient="records"),
    }

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    try:
        lc_history = [
            HumanMessage(content=m.content) if m.role == "user" else AIMessage(content=m.content)
            for m in request.chat_history
        ]

        result = rag_app.invoke({
            "question": request.question,
            "user_role": request.user_role,
            "category_filter": request.category_filter,
            "chat_history": lc_history,
            "context_docs": [],
            "tool_used": "RAG Vector Search",
            "tool_output": "",
            "answer": ""
        })

        log_chat_query(request.user_role, request.question, result["tool_used"])

        docs_payload = [
            {
                "metadata": doc.metadata,
                "page_content": doc.page_content
            }
            for doc in result.get("context_docs", [])
        ]

        return ChatResponse(
            answer=result["answer"],
            tool_used=result.get("tool_used", "RAG Vector Search"),
            tool_output=result.get("tool_output", ""),
            context_docs=docs_payload
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

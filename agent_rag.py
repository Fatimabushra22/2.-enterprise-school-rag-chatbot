from typing import TypedDict, List
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from database import query_enterprise_db


# 1. Pure-Python Embeddings (no heavy libraries or hashlib)
class SimpleEmbeddings(Embeddings):
    def _to_vec(self, text: str) -> List[float]:
        vec = [0.0] * 64
        for word in text.lower().split():
            idx = sum(ord(c) for c in word) % 64
            vec[idx] += 1.0
        return vec

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._to_vec(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._to_vec(text)


# 2. LangGraph State Definition
class AgentState(TypedDict):
    question: str
    user_role: str
    category_filter: str
    chat_history: List[BaseMessage]
    context_docs: List[Document]
    tool_used: str
    tool_output: str
    answer: str


# 3. Build LangChain + LangGraph RAG Agent
def build_rag_agent():
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)
    vector_store = InMemoryVectorStore(embedding=SimpleEmbeddings())

    policies = [
        Document(page_content="Annual fees: ₹85,000 (Primary), ₹1,05,000 (Middle), ₹1,25,000 (Senior). 10% sibling discount.",
                 metadata={"title": "Fee Policy", "source": "fee_policy.pdf", "document_id": "POL-01", "category": "Finance"}),
        Document(page_content="Admissions open in November for April session. Minimum age 6 years for Grade 1.",
                 metadata={"title": "Admission Policy", "source": "admission.pdf", "document_id": "POL-02", "category": "Admissions"}),
        Document(page_content="75% minimum attendance required for exams. Medical certificate needed for >3 days leave.",
                 metadata={"title": "Attendance Policy", "source": "attendance.pdf", "document_id": "POL-03", "category": "Academics"}),
        Document(page_content="Teachers get 12 casual leaves and 10 medical leaves per year. Lesson plans due Monday 9 AM.",
                 metadata={"title": "Staff Policy", "source": "hr_policy.pdf", "document_id": "POL-04", "category": "HR"}),
        Document(page_content="GPS buses with female attendants. Transport fees: ₹18,000 to ₹28,000 per year.",
                 metadata={"title": "Transport Policy", "source": "transport.pdf", "document_id": "POL-05", "category": "Safety"}),
    ]
    vector_store.add_documents(policies)

    # LangGraph Node 1: RBAC SQLite Tool + LangChain Vector Retrieval
    def retrieve_node(state: AgentState):
        q = state["question"].lower()
        db_words = ["profit", "revenue", "expense", "invest", "finance", "student", "class", "teacher", "staff", "director"]

        if any(w in q for w in db_words):
            state["tool_used"] = "Enterprise SQLite RBAC Tool"
            state["tool_output"] = query_enterprise_db(state["question"], state["user_role"])

        cat = state["category_filter"]
        state["context_docs"] = vector_store.similarity_search(
            state["question"],
            k=2,
            filter=None if cat == "All Categories" else lambda d: d.metadata.get("category") == cat
        )
        return state

    # LangGraph Node 2: Groq LLM Response Generation
    def generate_node(state: AgentState):
        if "ACCESS DENIED" in state["tool_output"]:
            state["answer"] = f"Access Denied: Your role (**{state['user_role']}**) cannot view this information."
            return state

        context = "\n".join(d.page_content for d in state["context_docs"])
        prompt = f"Role: {state['user_role']}\nDB Info: {state['tool_output']}\nPolicies: {context}\nAnswer clearly."
        messages = [SystemMessage(content=prompt)] + state["chat_history"][-4:] + [HumanMessage(content=state["question"])]
        state["answer"] = llm.invoke(messages).content
        return state

    # Compile LangGraph Workflow
    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)

    return vector_store, workflow.compile()

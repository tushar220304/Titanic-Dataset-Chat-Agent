from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from agent import get_agent, run_agent

app = FastAPI(
    title="Titanic Chat Agent API",
    description="API for analyzing the Titanic dataset using AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    chart: Optional[dict] = None


@app.get("/")
async def root():
    return {"status": "ok", "message": "Titanic Chat Agent API is running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        agent = get_agent()
        result = run_agent(agent, request.question)
        return ChatResponse(
            answer=result.get("answer", "I couldn't process that question."),
            chart=result.get("chart")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from fastapi import FastAPI,WebSocket, WebSocketDisconnect,Depends,HTTPException, Header
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.security import APIKeyHeader

import asyncio
from pathlib import Path
import time
from typing import Annotated


app = FastAPI()

API_KEY = "sam-1234"

api_key_header = APIKeyHeader(
    name="X-API-KEY"
)

users = {
    "free-123": "free",
    "premium-123": "premium",
    "admin":"admin"
}    

request_history = {}
idempotency_store = {}



def verify_api_key(api_key:str = Depends(api_key_header)):

    if api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )
    
    return api_key



def check_rate_limit(user_id:str, limit: int = 5, window: int = 10):
    current_time = time.time()

    if user_id not in request_history:
        request_history[user_id] = []

    request_history[user_id] = [timestamp for timestamp in request_history[user_id] if current_time - timestamp < window]

    request_count = len(request_history[user_id])

    if request_count >= limit:
        return False

    request_history[user_id].append(current_time)
    return True

async def generate_stream():
    tokens = ["Hello", "World", "!", "This", "is", "a", "streaming", "response", "."]
    for token in tokens:
        await asyncio.sleep(0.5) 
        yield f"data: {token}\n"
          # Simulate delay



def get_role(api_key:str = Depends(api_key_header)):

    role = users.get(api_key)
    if role is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )
    return role

@app.post('/secure-chat')
async def secure_chat(
    message:str,
    api_key: str = Depends(verify_api_key)
):
    return {
        "answer:" f"Secure AI response for {message}"
    }

@app.post('/premium-chat')
async def premium_chat(
    message:str,
    role:str = Depends(get_role)
):
    if role not in ["premium", "admin"]:
        raise HTTPException(
            status_code=401,
            detail="Invalid role"
        )
    return {
        "answer" : f"Premium AI answered: {message}"
    }



@app.get("/stream")
async def stream():
    return StreamingResponse(generate_stream(), media_type="text/event-stream")

@app.get("/websocket/interface", response_class=HTMLResponse)
async def websocket_test_page():
    html_path = Path("websocket.html")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))

@app.post("/idempotent-key")
async def idempotent_key(message : str, idempotency_key: Annotated[str, Header()]):

    if idempotency_key in idempotency_store:
        print("Duplicate key detected")
        return idempotency_store[idempotency_key]

    print("New request. Calling LLM...")


    result = {
        "answer" : f"AI generated result for {message}"
    }

    idempotency_store[idempotency_key] = result

    return result



@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()

            await websocket.send_text(f"Message received: {data}")

            await asyncio.sleep(1)

            await websocket.send_text("AI is thinking...")

            await asyncio.sleep(2)

            await websocket.send_text(f"AI answer for {data}")

    except WebSocketDisconnect:
        print("Client disconnected")


@app.get('/rate_limit')
async def rate_limit(user_id):

    check_limit = await check_rate_limit(user_id)
    if not check_limit:
        raise HTTPException(status_code=429, detail="Too many requests")
    return {"message" : "Request accepted"}



@app.get("/", response_class=HTMLResponse)
async def home():
    html = Path("websocket.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)

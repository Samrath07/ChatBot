from fastapi import FastAPI,WebSocket, WebSocketDisconnect,Depends,HTTPException
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.security import APIKeyHeader

import asyncio
from pathlib import Path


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



def verify_api_key(api_key:str = Depends(api_key_header)):

    if api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )
    
    return api_key

@app.post('/secure-chat')
async def secure_chat(
    message:str,
    api_key: str = Depends(verify_api_key)
):
    return {
        "answer:" f"Secure AI response for {message}"
    }

def get_role(api_key:str = Depends(api_key_header)):

    role = users.get(api_key)
    if role is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )
    return role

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

async def generate_stream():
    tokens = ["Hello", "World", "!", "This", "is", "a", "streaming", "response", "."]
    for token in tokens:
        await asyncio.sleep(0.5) 
        yield f"data: {token}\n"
          # Simulate delay

@app.get("/stream")
async def stream():
    return StreamingResponse(generate_stream(), media_type="text/event-stream")

@app.get("/websocket/interface", response_class=HTMLResponse)
async def websocket_test_page():
    html_path = Path("websocket.html")
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/", response_class=HTMLResponse)
async def home():
    html = Path("websocket.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)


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



    
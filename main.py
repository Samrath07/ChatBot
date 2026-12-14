from fastapi import FastAPI,WebSocket
from fastapi.responses import StreamingResponse, HTMLResponse
import asyncio
from pathlib import Path

app = FastAPI()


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



    
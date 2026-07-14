import os
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request

app = FastAPI(title="Silentmode Cloud Server")

active_connections: dict[str, WebSocket] = {}

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    active_connections[client_id] = websocket
    print(f"[Control] Client '{client_id}' connected and ready.")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if client_id in active_connections:
            del active_connections[client_id]
        print(f"[Control] Client '{client_id}' disconnected.")

@app.post("/trigger-download/{client_id}")
async def trigger_download(client_id: str):
    if client_id not in active_connections:
        return {"status": "error", "message": f"Client '{client_id}' is offline."}
    
    await active_connections[client_id].send_json({"action": "INITIATE_UPLOAD"})
    return {"status": "success", "message": f"Download command routed to client '{client_id}'."}

@app.post("/upload/{client_id}")
async def receive_file_stream(client_id: str, request: Request):
    output_dir = "./storage"
    os.makedirs(output_dir, exist_ok=True)
    destination_path = os.path.join(output_dir, f"{client_id}_downloaded.txt")
    
    print(f"[Data] Receiving incoming stream from '{client_id}'...")
    try:
        with open(destination_path, "wb") as buffer:
            # Read the raw stream efficiently without holding it in memory
            async for chunk in request.stream():
                buffer.write(chunk)
        
        print(f"[Data] File transfer complete. Saved to: {destination_path}")
        return {"status": "success", "saved_path": destination_path}
    except Exception as e:
        print(f"[Data] Transfer failed: {str(e)}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
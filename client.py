import asyncio
import os
import json
import websockets
import httpx

CLIENT_ID = "restaurant_bangi_01"
# Pointing to the new port 8001
SERVER_HOST = "localhost:8001"
FILE_PATH = os.path.expanduser("~/file_to_download.txt")

async def stream_file_to_server():
    if not os.path.exists(FILE_PATH):
        print(f"[Error] Target file does not exist at {FILE_PATH}")
        return

    async def file_chunk_generator():
        with open(FILE_PATH, "rb") as f:
            while chunk := f.read(1024 * 1024): 
                yield chunk

    upload_url = f"http://{SERVER_HOST}/upload/{CLIENT_ID}"
    print(f"[Data Channel] Starting streaming upload to cloud server...")
    
    async with httpx.AsyncClient(timeout=None) as client:
        try:
            response = await client.post(upload_url, content=file_chunk_generator())
            if response.status_code == 200:
                print(f"[Data Channel] Upload complete! Response: {response.json()}")
            else:
                print(f"[Data Channel] Upload failed. HTTP Status: {response.status_code}")
        except Exception as e:
            print(f"[Data Channel] Connection error during upload: {e}")

async def listen_control_channel():
    ws_url = f"ws://{SERVER_HOST}/ws/{CLIENT_ID}"
    
    while True:
        try:
            print(f"[Control Channel] Connecting to cloud at {ws_url}...")
            async with websockets.connect(ws_url) as websocket:
                print("[Control Channel] Connected. Standing by for cloud instructions...")
                
                async for message in websocket:
                    command = json.loads(message)
                    if command.get("action") == "INITIATE_UPLOAD":
                        print("[Control Channel] Trigger received from cloud.")
                        asyncio.create_task(stream_file_to_server())
        except Exception as e:
            print(f"[Control Channel] Connection lost. Re-establishing in 5 seconds... ({e})")
            await asyncio.sleep(5)

if __name__ == "__main__":
    if not os.path.exists(FILE_PATH):
        print(f"Generating 100MB test file at {FILE_PATH}...")
        os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)
        with open(FILE_PATH, "wb") as f:
            f.write(b"Silentmode Assignment Dummy Data Stream String\n" * 2200000) 
            
    asyncio.run(listen_control_channel())
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
from datetime import datetime
import uvicorn

app = FastAPI()

# Store connected clients
connected_clients = set()

@app.websocket("/")
async def websocket_endpoint(websocket: WebSocket):
    """Handle WebSocket connections and audio streaming"""
    await websocket.accept()
    
    client_id = id(websocket)
    connected_clients.add(websocket)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Client {client_id} connected")
    
    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connection",
            "message": "Connected to server",
            "timestamp": datetime.now().isoformat()
        })
        
        # Listen for messages from client
        while True:
            message = await websocket.receive()
            
            # Handle binary audio data (16-bit PCM, 16kHz, mono)
            if "bytes" in message:
                audio_data = message["bytes"]
                audio_size = len(audio_data)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Received PCM audio from {client_id}: {audio_size} bytes")
                
                # TODO: Process audio here (send to agent, etc.)
                # For now, just acknowledge receipt
                await websocket.send_json({
                    "type": "audio_received",
                    "size": audio_size,
                    "format": "16-bit PCM, 16kHz, mono",
                    "timestamp": datetime.now().isoformat()
                })
                
            # Handle text/JSON messages
            elif "text" in message:
                text_data = message["text"]
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Received from {client_id}: {text_data}")
                
                try:
                    data = json.loads(text_data)
                    await websocket.send_json({
                        "type": "message_received",
                        "data": data,
                        "timestamp": datetime.now().isoformat()
                    })
                except json.JSONDecodeError:
                    # Plain text message
                    await websocket.send_json({
                        "type": "text_received",
                        "message": text_data,
                        "timestamp": datetime.now().isoformat()
                    })
                    
    except WebSocketDisconnect:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Client {client_id} disconnected")
    finally:
        # Unregister client
        connected_clients.discard(websocket)

@app.get("/")
async def get():
    """Health check endpoint"""
    return {"status": "Server is running", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    print("Starting FastAPI WebSocket server...")
    uvicorn.run(app, host="localhost", port=8765)

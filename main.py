from fastapi import FastAPI, Request
import requests
from mcp_server import ask_ai
from pyngrok import ngrok
import uvicorn
import requests
ngrok.set_auth_token("2oWcGacRICIuaOZfsSkCxPc2Oj4_23C8tkKf2Ad2AcLCXkNb7")
app = FastAPI()

app.post("/slack/events")
async def slack_events(request: Request):
    data = await request.json()

    # ✅ Handle Slack URL verification
    if data.get("type") == "url_verification":
        return {"challenge": data["challenge"]}

    # ✅ Handle real events here
    if data.get("type") == "event_callback":
        event = data["event"]
        print("Received event:", event)

    return {"status": "ok"}

if __name__ == "__main__":
    # Start ngrok tunnel on port 8000
    public_url = ngrok.connect(8000)
    print("ngrok tunnel URL:", public_url)
    # Start FastAPI app
    uvicorn.run(app, host="0.0.0.0", port=8000)
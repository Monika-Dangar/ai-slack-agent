# app.py

import os
import asyncio
from threading import Thread
from flask import Flask, request, jsonify
from slack_sdk.signature import SignatureVerifier
from dotenv import load_dotenv
from slack_handler.events_router import handle_slack_event
from slack_handler.interactive_router import handle_interactive

load_dotenv()

app = Flask(__name__)

SLACK_SIGNING_SECRET = os.getenv("SLACK_SIGNING_SECRET")
verifier = SignatureVerifier(SLACK_SIGNING_SECRET)

def run_async(coroutine):
    """Run async function in a new event loop in a separate thread"""
    def _run():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(coroutine)
        loop.close()
    
    thread = Thread(target=_run)
    thread.start()

@app.route("/slack/events", methods=["POST"])
def slack_events():
    """
    Route for handling Slack events.
    IMMEDIATELY returns 200 OK, processes in background.
    """
    # Slack signature verification
    try:
        if not verifier.is_valid_request(request.get_data(), request.headers):
            print("⚠️ Invalid Slack signature")
            return "invalid signature", 400
    except Exception as e:
        print(f"Signature check error: {e}")
        return "signature error", 400

    payload = request.get_json()
    
    # Slack URL verification (must respond immediately)
    if "challenge" in payload:
        print("Received Slack URL verification challenge.")
        return jsonify({"challenge": payload["challenge"]})
    
    # Process event in background thread
    print(f"Received event, processing in background...")
    run_async(handle_slack_event(payload))
    
    # Return 200 OK immediately to prevent retries
    return jsonify({"status": "ok"}), 200

@app.route("/slack/interactive", methods=["POST"])
def slack_interactive():
    """
    Route for handling interactive components.
    IMMEDIATELY returns 200 OK, processes in background.
    """
    # Slack signature verification
    try:
        if not verifier.is_valid_request(request.get_data(), request.headers):
            print("⚠️ Invalid Slack signature")
            return "invalid signature", 400
    except Exception as e:
        print(f"Signature check error: {e}")
        return "signature error", 400
        
    payload = request.form.get("payload")
    
    # Process interaction in background
    print(f"Received interaction, processing in background...")
    run_async(handle_interactive(payload))
    
    # Return 200 OK immediately
    return "", 200


if __name__ == "__main__":
    print("Starting Flask app...")
    app.run(host="0.0.0.0", port=3000, debug=False)  # Set debug=False in production
# slack_handler/events_router.py

import json
from agent.controller import zenbot_decide_and_execute
from slack_handler.slack_client import bot

ZBOT_NAME = "AI Agent"

async def handle_slack_event(payload):
    """
    Handles incoming Slack events.
    Note: This runs in a background thread, so no need to return anything.
    """
    print(f"Processing Slack event in background")

    event = payload.get("event", {})
    event_type = event.get("type")
    print(f"Event type: {event_type}")

    # Only respond when mentioned
    if event_type == "app_mention":
        user_id = event.get("user")
        text = event.get("text")
        channel = event.get("channel")
        thread_ts = event.get("thread_ts") or event.get("ts")

        print(f"App mention from {user_id} in {channel}: {text}")

        # Show "thinking" message
        try:
            bot.chat_postEphemeral(
                channel=channel,
                user=user_id,
                text=f"🧘 AI Agent is thinking..."
            )
            print(f"Posted 'thinking' message")
        except Exception as e:
            print(f"Error posting thinking message: {e}")

        # Process the request
        try:
            await zenbot_decide_and_execute(
                user_message=text,
                channel_id=channel,
                thread_ts=thread_ts,
                user_id=user_id
            )
            print(f"Finished processing request")
        except Exception as e:
            print(f"Error in zenbot_decide_and_execute: {e}")
            bot.chat_postEphemeral(
                channel=channel,
                user=user_id,
                text=f"❌ An error occurred: {str(e)}"
            )

    else:
        print(f"Ignoring event type: {event_type}")
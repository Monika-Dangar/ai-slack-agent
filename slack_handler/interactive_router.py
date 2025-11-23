# slack_handler/interactive_router.py

import json
from slack_handler.slack_client import user, bot

async def handle_interactive(payload_raw):
    """
    Handles incoming interactive events from Slack (button clicks).
    """
    print(f"[interactive] Handling button click")
    
    try:
        payload = json.loads(payload_raw)
        print(f"[interactive] Parsed payload")
        
    except json.JSONDecodeError as e:
        print(f"[interactive] Failed to parse: {e}")
        return ""
    
    # Check if this is a view submission (modal)
    if payload.get("type") == "view_submission":
        return await handle_modal_submission(payload)
    
    action = payload["actions"][0]["action_id"]
    channel = payload["channel"]["id"]
    button_value = payload["actions"][0]["value"]
    user_id = payload["user"]["id"]

    print(f"[interactive] Action: {action}, User: {user_id}")

    if action == "send_message":
        print(f"[interactive] Sending message")
        
        try:
            # Parse the button value (contains draft info)
            draft_data = json.loads(button_value)
            message_text = draft_data["text"]
            in_thread = draft_data.get("in_thread", False)
            thread_ts = draft_data.get("thread_ts")
            target_user = draft_data.get("target_user")
            
            print(f"[interactive] in_thread: {in_thread}")
            print(f"[interactive] thread_ts: {thread_ts}")
            print(f"[interactive] Message: {message_text}")
            
            # Send message
            if in_thread and thread_ts:
                # Send as threaded reply to target's message
                print(f"[interactive] Sending as threaded reply")
                response = user.chat_postMessage(
                    channel=channel,
                    text=message_text,
                    thread_ts=thread_ts
                )
                confirmation = "Message sent in thread!"
            else:
                # Send as normal channel message
                print(f"[interactive] Sending as channel message")
                response = user.chat_postMessage(
                    channel=channel,
                    text=message_text
                )
            
            print(f"[interactive] Message sent successfully")
            
            # Confirm to user
            # bot.chat_postEphemeral(
            #     channel=channel,
            #     user=user_id,
            #     text=confirmation
            # )
            
        except json.JSONDecodeError:
            print(f"[interactive] Using fallback format")
            bot.chat_postEphemeral(
                channel=channel,
                user=user_id,
                text="Could not parse draft data."
            )
            
        except Exception as e:
            print(f"[interactive] Error sending: {e}")
            import traceback
            traceback.print_exc()
            bot.chat_postEphemeral(
                channel=channel,
                user=user_id,
                text=f"Failed to send: {str(e)}"
            )
        
        return ""

    if action == "edit_message":
        print("[interactive] Opening edit modal")

        try:
            trigger_id = payload.get("trigger_id")

            # Parse full metadata (JSON) from the button
            metadata = json.loads(button_value)

            draft_text = metadata["text"]

            bot.views_open(
                trigger_id=trigger_id,
                view={
                    "type": "modal",
                    "callback_id": "edit_draft_modal",
                    "title": {"type": "plain_text", "text": "Edit Draft"},
                    "submit": {"type": "plain_text", "text": "Send"},
                    "close": {"type": "plain_text", "text": "Cancel"},

                    # Keep full metadata (thread info)
                    "private_metadata": json.dumps(metadata),

                    "blocks": [
                        {
                            "type": "input",
                            "block_id": "message_input",
                            "element": {
                                "type": "plain_text_input",
                                "action_id": "message_text",
                                "multiline": True,
                                "initial_value": draft_text
                            },
                            "label": {
                                "type": "plain_text",
                                "text": "Edit your message"
                            }
                        }
                    ]
                }
            )

            print("[interactive] Edit modal opened")

        except Exception as e:
            print("[interactive] Error opening modal:", e)
            import traceback
            traceback.print_exc()

        return ""

async def handle_modal_submission(payload):
    print("[interactive] Handling modal submission")

    try:
        view = payload["view"]
        user_id = payload["user"]["id"]

        # Load stored metadata (JSON)
        metadata = json.loads(view["private_metadata"])

        # Extract values from metadata
        original_text = metadata.get("text")
        in_thread = metadata.get("in_thread", False)
        thread_ts = metadata.get("thread_ts")
        channel = metadata.get("channel_id")  # ✅ Correct key

        # Updated text from modal
        updated_text = view["state"]["values"]["message_input"]["message_text"]["value"]

        print("[interactive] Updated message:", updated_text)
        print("[interactive] Metadata:", metadata)

        # Ensure channel exists
        if not channel:
            print("[interactive] Missing channel_id in metadata!")
            return {
                "response_action": "errors",
                "errors": {"message_input": "Missing channel information. Cannot send message."}
            }

        # Send the message appropriately
        if in_thread and thread_ts:
            print("[interactive] Sending updated message in thread")
            user.chat_postMessage(
                channel=channel,
                text=updated_text,
                thread_ts=thread_ts
            )
        else:
            print("[interactive] Sending updated message in channel")
            user.chat_postMessage(
                channel=channel,
                text=updated_text
            )

        # Clear the modal after successful send
        return {"response_action": "clear"}

    except Exception as e:
        print("[interactive] Error sending updated message:", e)
        import traceback
        traceback.print_exc()
        return {
            "response_action": "errors",
            "errors": {"message_input": "Something went wrong while sending the message."}
        }

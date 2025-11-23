# agent/controller.py

import json
from agent.prompts import SYSTEM_PROMPT
from agent.gemini_client import call_gemini
from agent.tools import TOOLS
from slack_handler.slack_client import bot

async def zenbot_decide_and_execute(user_message, channel_id, thread_ts, user_id):
    """
    Decide and execute the next action based on the user message.
    """
    print(f"[controller] Processing: {user_message}")
    prompt = f"{SYSTEM_PROMPT}\n\nUser said: {user_message}"

    # Call Gemini with JSON mode for decision
    raw = await call_gemini(prompt, json_mode=True)
    print(f"[controller] Gemini decision: {raw[:200]}")

    try:
        decision = json.loads(raw)
    except json.JSONDecodeError:
        print(f"[controller] Failed to parse JSON: {raw}")
        bot.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            text="❌ AI Agent encountered an error understanding your request."
        )
        return

    tool = decision.get("tool")
    print(f"[controller] Tool selected: {tool}")

    # Normal chat response
    if tool == "none":
        reply_text = decision.get("reply", "I'm not sure how to help with that.")
        bot.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            text=reply_text
        )
        return

    # Tool execution
    tool_func = TOOLS.get(tool)
    if not tool_func:
        print(f"[controller] Unknown tool: {tool}")
        bot.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            text="❌ AI Agent does not recognize this tool."
        )
        return

    # Add context to tool args
    decision.setdefault("args", {})
    decision["args"].update({
        "channel_id": channel_id,
        "thread_ts": thread_ts,
        "user_id": user_id
    })

    print(f"[controller] Executing tool '{tool}'")
    
    try:
        result = await tool_func(decision["args"])
        print(f"[controller] Tool returned: {type(result)}")
        
        # Handle draft_reply specially (returns dict)
        if tool == "draft_reply" and isinstance(result, dict):
            draft_text = result["text"]
            target_user = result["target_user"]
            original_msg = result["original_message"]
            reply_thread_ts = result.get("thread_ts")
            in_thread = result.get("in_thread", False)
            
            # Format the display message
            thread_indicator = " 🧵 (in thread)" if in_thread and reply_thread_ts else ""
            # display_text = f"Draft Reply to <@{target_user}*{thread_indicator}:\n\n> {original_msg}\n\nYour reply:\n{draft_text}"
            display_text = f"{draft_text}"
            
            # Prepare button data
            # button_data = {
            #     "text": draft_text,
            #     "target_user": target_user,
            #     "channel_id": channel_id  # Add channel for modal
            # }

            # Prepare button data (full metadata for both buttons)
            button_data = {
                "text": draft_text,
                "target_user": target_user,
                "original_message": original_msg,
                "channel_id": channel_id,
                "in_thread": in_thread,
                "thread_ts": reply_thread_ts
            }

            # Add thread_ts only if in_thread is True
            if in_thread and reply_thread_ts:
                button_data["thread_ts"] = reply_thread_ts
                button_data["in_thread"] = True
            else:
                button_data["in_thread"] = False
            
            # Show draft with buttons
            bot.chat_postEphemeral(
                channel=channel_id,
                user=user_id,
                text=display_text,
                blocks=[
                    {
                        "type": "section",
                        "text": {"type": "mrkdwn", "text": display_text}
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "Send"},
                                "style": "primary",
                                "action_id": "send_message",
                                "value": json.dumps(button_data)
                            },
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "Edit"},
                                "action_id": "edit_message",
                                # "value": display_text
                                "value": json.dumps(button_data)
                            }
                        ]
                    }
                ]
            )
            print("[controller] Posted draft with buttons")
            
        else:
            # For other tools, just show the result
            bot.chat_postEphemeral(
                channel=channel_id,
                user=user_id,
                text=result
            )
            
    except Exception as e:
        print(f"[controller] Error executing tool: {e}")
        import traceback
        traceback.print_exc()
        bot.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            text=f"❌ Error: {str(e)}"
        )
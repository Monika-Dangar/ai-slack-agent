# agent/tools.py

from slack_handler.slack_client import bot, user
from agent.gemini_client import call_gemini
import json
import re

async def draft_reply(args):
    """
    Drafts an intelligent reply to a target user's last message.
    """
    print(f"[draft_reply] Starting with args: {args}")

    channel = args["channel_id"]
    thread = args["thread_ts"]
    requester = args["user_id"]

    # 1️⃣ Extract target_user and in_thread flag
    target_user_raw = args.get("target_user", "")
    in_thread = args.get("in_thread", False)  # Check if user wants threaded reply
    
    # Clean up the user ID (remove <@ and >)
    target_user = target_user_raw.replace("<@", "").replace(">", "")
    
    print(f'[draft_reply] Cleaned target_user: {target_user}, in_thread: {in_thread}')
    
    if not target_user:
        print("[draft_reply] No target user provided")
        return "❌ Please specify a target user to reply to."

    # 2️⃣ Fetch conversation history
    try:
        history = bot.conversations_history(channel=channel, limit=50)
        messages = history["messages"]
        print(f'[draft_reply] Fetched {len(messages)} messages from history')
    except Exception as e:
        print(f"[draft_reply] Error fetching history: {e}")
        return "❌ Could not fetch conversation history."

    # 3️⃣ Find last message from target user
    target_text = None
    target_message_ts = None
    
    for m in messages:
        if m.get("user") == target_user:
            target_text = m.get("text")
            target_message_ts = m.get("ts")  # Get the timestamp of target's message
            break

    if not target_text:
        print(f"[draft_reply] No message found from user {target_user}")
        return f"❌ Could not find recent message from <@{target_user}>."

    print(f"[draft_reply] Found target message: {target_text}")
    print(f"[draft_reply] Target message timestamp: {target_message_ts}")

    # 4️⃣ Generate intelligent reply using Gemini
    reply_prompt = f"""You are helping someone draft a Slack reply.

Someone said: "{target_text}"

Write a brief, natural response (1-2 sentences). Sound professional but friendly.
Examples: "Got it!", "Sure thing!", "On it!", "Will do!"

IMPORTANT: Return ONLY the reply text. No JSON, no quotes, no explanation."""

    try:
        ai_reply = await call_gemini(reply_prompt, json_mode=False)
        
        # Clean up response - remove any JSON formatting
        ai_reply = ai_reply.strip()
        
        # If Gemini still returns JSON, extract the text
        if ai_reply.startswith('{'):
            try:
                parsed = json.loads(ai_reply)
                ai_reply = parsed.get('reply', ai_reply)
            except:
                pass
        
        # Remove quotes if present
        ai_reply = ai_reply.strip('"').strip("'")
        
        print(f"[draft_reply] Generated reply: {ai_reply}")
        
    except Exception as e:
        print(f"[draft_reply] Error generating reply: {e}")
        return "❌ Could not generate reply."

    # 5️⃣ Return formatted draft with metadata
    draft = {
        "text": ai_reply,
        "target_user": target_user,
        "original_message": target_text,
        "thread_ts": target_message_ts if in_thread else None,  # Use target's message ts for threading
        "in_thread": in_thread
    }
    
    return draft

async def summarize_channel(args):
    channel = args["channel_id"]

    try:
        history = bot.conversations_history(channel=channel, limit=50)
        messages = history["messages"]

        cleaned_messages = []

        for msg in messages:
            text = msg.get("text", "")
            if not text:
                continue

            # Find mentions like <@U123456>
            user_ids = re.findall(r"<@([A-Z0-9]+)>", text)

            for uid in user_ids:
                # Get user info (display name)
                info = bot.users_info(user=uid)
                profile = info["user"]["profile"]
                display = profile.get("display_name") or profile.get("real_name") or uid

                # Replace <@UID> with @Name
                text = text.replace(f"<@{uid}>", f"@{display}")

            cleaned_messages.append(text)

        if not cleaned_messages:
            return "📭 No messages found in this channel."

        prompt = f"""Summarize these Slack messages in 3–4 bullet points:

{chr(10).join(cleaned_messages[:20])}

Keep it brief and clear."""

        summary = await call_gemini(prompt, json_mode=False)

        return f"Channel Summary:\n\n{summary}"

    except Exception as e:
        print(e)
        return "❌ Could not summarize the channel."

async def summarize_workspace(args):
    print("[summarize_workspace] Starting")
    all_msgs = []

    try:
        channels = bot.conversations_list()["channels"]
        print(f"[summarize_workspace] Found {len(channels)} channels")

        # Get bot's user ID (needed for membership check)
        bot_user_id = bot.auth_test()["user_id"]

        for ch in channels[:5]:  # Limit to 5 channels
            try:
                # 🔹 Check if bot is in the channel
                members = bot.conversations_members(channel=ch["id"])["members"]
                if bot_user_id not in members:
                    print(f"Skipping {ch['name']} — bot not in channel")
                    continue

                # 🔹 Only call conversations.history if bot is inside
                h = bot.conversations_history(channel=ch["id"], limit=10)

                for m in h["messages"]:
                    if m.get("text"):
                        all_msgs.append(m.get("text"))

            except Exception as e:
                print(f"Skipping channel {ch['name']} due to error: {e}")
                continue
        
        if not all_msgs:
            return "📭 No messages found in workspace."

        summary_prompt = f"""Summarize these workspace messages in 4–5 bullet points:

{chr(10).join(all_msgs[:30])}

Focus on main activities and updates."""

        summary = await call_gemini(summary_prompt, json_mode=False)

        return f"Workspace Summary:\n\n{summary}"

    except Exception as e:
        print(f"[summarize_workspace] Error: {e}")
        return "❌ Could not summarize the workspace."


async def summarize_mentions(args):
    """
    Summarizes the recent mentions of the user.
    """
    print(f"[summarize_mentions] Starting")
    user_id = args["user_id"]
    channel = args["channel_id"]

    try:
        history = bot.conversations_history(channel=channel, limit=50)
        messages = [m.get("text") for m in history["messages"] 
                   if f"<@{user_id}>" in m.get("text", "")]
        
        if not messages:
            return "📭 No recent mentions found."
        
        summary_prompt = f"""Summarize these messages where the user was mentioned:

{chr(10).join(messages)}

List key points in bullet format."""

        summary = await call_gemini(summary_prompt, json_mode=False)
        
        return f"Your Mentions:\n\n{summary}"
        
    except Exception as e:
        print(f"[summarize_mentions] Error: {e}")
        return "❌ Could not summarize your mentions."


TOOLS = {
    "draft_reply": draft_reply,
    "summarize_channel": summarize_channel,
    "summarize_workspace": summarize_workspace,
    "summarize_mentions": summarize_mentions,
}
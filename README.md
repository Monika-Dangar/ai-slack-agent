# 🧘 AI Slack Agent (Gemini 2.5 Flash + Slack Events API)

AI Agent is a fully automated, intelligent Slack assistant powered by **Gemini 2.5 Flash** using **JSON tool-calling**, integrated through the **Slack Events API** with a lightweight **Flask** backend.

AI Agent acts calmly and intelligently:
- Responds only when mentioned (`@AI Agent`)
- Thinks quietly via ephemeral messages visible only to the owner
- Generates drafts instead of auto-sending messages
- Provides “Send/Edit” button workflows
- Can summarize channels, mentions, or the whole workspace
- Can draft replies on your behalf
- Uses your *user token* only when you confirm sending a message

Built for reliability, privacy, and complete control.

---

## 📁 Project Structure

```
ai-slack-agent/
│
├── app.py
├── requirements.txt
│
├── slack_handler/
│   ├── verifier.py
│   ├── events_router.py
│   ├── interactive_router.py
│   ├── slack_client.py
│
├── agent/
│   ├── controller.py
│   ├── tools.py
│   ├── prompts.py
│   ├── gemini_client.py
│
```

---

## 🚀 Features

### 🤖 Smart AI Agent
- Uses **Gemini 2.5 Flash** in tool-calling JSON mode.
- Fully structured decision-making (draft_reply, summarize_channel, etc.)
- Makes no unsafe assumptions.
- Returns deterministic JSON ensuring backend stability.

### 🔐 Private & Controlled
- All replies are **ephemeral** (visible only to you).
- Draft messages ALWAYS require human approval.
- Never auto-posts using user token.

### 🧩 Buttons Workflow
Every draft AI Slack Agent creates includes:
- **Send button** → Posts using your user token
- **Edit button** → Opens draft modification flow

### 💬 Supported AI Tools
- `draft_reply`
- `summarize_channel`
- `summarize_mentions`
- `summarize_workspace`
- When no specific tool is mentioned, AI Slack Agent engages in a normal chat.

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the project

```bash
git clone <your-repo-url>
cd ai-slack-agent
```

---

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

### 3️⃣ Create `.env` file

```
SLACK_BOT_TOKEN=xoxb-...
SLACK_USER_TOKEN=xoxp-...
SLACK_SIGNING_SECRET=...
GEMINI_API_KEY=...
OWNER_USER_ID=U12345678
```

---

## 🧪 Run Locally

### Start backend

```bash
flask run --port 3000
```

---

### Start ngrok

```bash
ngrok http 3000
```

Copy your URL:

```
https://abcdef1234.ngrok.io
```

---

## 🔗 Slack Configuration

### Go to:

**Slack App → Basic Information → Event Subscriptions**

Enable → Set Request URL:

```
https://YOUR_NGROK_URL/slack/events
```

### Subscribe to events:

- `app_mention`
- `message.channels`

---

### Configure Interactivity

**Slack App → Interactivity & Shortcuts**

Set Interactivity URL:

```
https://YOUR_NGROK_URL/slack/interactive
```

---

## 🛠 How AI Agent Works

### 1. You mention ZenBot:

```
@AI Slack Agent reply to @john please
```

### 2. AI Agent sends ephemeral “🧘 AI Agent is focusing...”

### 3. AI Agent uses Gemini (tool-calling JSON)

Gemini returns:

```json
{
  "tool": "draft_reply",
  "args": {
    "target_user": "U88XYZ"
  }
}
```

### 4. Backend executes `draft_reply`

### 5. AI Agent shows ephemeral message:

```
Draft:
"Hey John, here's an update…"

[Send] [Edit]
```

### 6. You click **Send** → posted using user token.

---

## 🔍 Example Commands

### Draft reply:
```
@AI Agent draft a reply to @john
```

### Summarize channel:
```
@AI Agent summarize this channel
```

### Summarize workspace:
```
@AI Agent workspace summary
```

### Summarize your mentions:
```
@AI Agent what did people say about me?
```

---

## 📦 Deployment

AI Agent can be deployed on:

- Railway
- Render
- Fly.io
- AWS Lambda + API Gateway
- Docker + Cloud Run

(Ask me any time and I will auto-generate a deploy setup.)

---

## 🧘 Philosophy

AI Agent is designed to be:

- **Calm**
- **Trustworthy**
- **Non-intrusive**
- **Human-approved**
- **Safe & predictable**

It never:
- Posts without permission
- Replies publicly unless instructed
- Acts outside of owner’s view

AI Agent is not a spammy bot — it is your personal Slack assistant.

---

## 📄 License

MIT License  
Made with ❤️ & 🧘 calmness.
# slack_handler/slack_client.py

import os
from slack_sdk import WebClient

bot = WebClient(token=os.environ["SLACK_BOT_TOKEN"])
user = WebClient(token=os.environ["SLACK_USER_TOKEN"])

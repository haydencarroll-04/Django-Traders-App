"""
TEMPLATE -- copy this file to agent_settings.py and put your own key in it. agent_settings.py is git-ignored.

Settings for this computer only: the language model the assistant uses (Cohere).

settings.py copies these values into the environment when the server starts, so agent/model.py
finds them without any terminal commands. This file holds the key, so it is listed in .gitignore and
must be left out of every zip handed out.
"""

# The Cohere chat-completions address and model (see the Week 12 guide).
AGENT_MODEL_URL = "https://api.cohere.com/compatibility/v1/chat/completions"
AGENT_MODEL_NAME = "command-r7b-12-2024"

# Paste your Cohere key between the quotes (copy this file to agent_settings.py first).
AGENT_MODEL_KEY = "YOUR_COHERE_KEY_HERE"

# Seconds to wait for one reply; leave empty for the default of 60.
AGENT_MODEL_TIMEOUT = ""

import json
import os
from typing import List, Dict

from dotenv import load_dotenv


def load_env():
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set in environment.")
    if not os.getenv("YOUTUBE_API_KEY"):
        raise RuntimeError("YOUTUBE_API_KEY is not set in environment.")


def load_channels_config(path: str = "channels.json") -> List[Dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

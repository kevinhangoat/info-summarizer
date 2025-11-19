from __future__ import annotations

import os

from config import load_env, load_channels_config
from youtube_source import YouTubeChannelSource
from summarizer_openai import OpenAISummarizer
from agent import MarketContentAgent, SingleVideoAgent
import sys


def build_sources() -> list:
    youtube_api_key = os.getenv("YOUTUBE_API_KEY")

    channels = load_channels_config()

    sources = []
    for ch in channels:
        src = YouTubeChannelSource(
            channel_id=ch["channel_id"],
            channel_name=ch["name"],
            api_key=youtube_api_key,
            max_videos_per_run=ch.get("max_videos_per_run", 3),
        )
        sources.append(src)

    # Example for future:
    # from reddit_source import RedditSource
    # sources.append(RedditSource(subreddit="Forex"))

    return sources


def main():
    load_env()

    # OpenAI client uses OPENAI_API_KEY from env automatically
    summarizer = OpenAISummarizer(model="gpt-4.1-mini")
    sources = build_sources()

    if len(sys.argv) > 1:
        # Process single video from command line argument
        youtube_url = sys.argv[1]
        agent = SingleVideoAgent(summarizer=summarizer)
        agent.run(youtube_url)
    else:
        # Normal operation
        agent = MarketContentAgent(
            sources=sources,
            summarizer=summarizer,
            state_path="state.json",
        )
        agent.run()


if __name__ == "__main__":
    main()

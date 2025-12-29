from __future__ import annotations

import json
import os
from typing import List, Dict

from interfaces import ContentSource, Summarizer
from youtube_source import YouTubeChannelSource
import re

class SingleVideoAgent:
    def __init__(self, summarizer: Summarizer):
        self.summarizer = summarizer

    def run(self, video_url: str):
        """
        Summarize a single YouTube video given its URL.
        """
        
        # Extract video info using YouTube API
        source = YouTubeChannelSource(channel_id="", channel_name="", api_key=os.getenv("YOUTUBE_API_KEY", ""))
        video_id = self._extract_video_id(video_url)
        
        if not video_id:
            print("Invalid YouTube URL")
            return
        
        # Fetch video details
        item = source.fetch_video_details(video_id)
        
        if item:
            print(f"\n--- Video: {item.title} ({item.url}) ---")
            summary = self.summarizer.summarize(item)
            print(summary)
            print("\n" + "=" * 80)

            os.makedirs("history", exist_ok=True)
            slug = re.sub(r"\W+", "_", item.title).strip("_") or "video"
            history_path = os.path.join("history", f"{slug}.txt")
            with open(history_path, "w", encoding="utf-8") as f:
                f.write(f"{item.url}\n\n{summary}\n")
        else:
            print("Could not fetch video details")
    
    def _extract_video_id(self, url: str) -> str:
        """Extract video ID from various YouTube URL formats."""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
            r'youtube\.com\/embed\/([^&\n?#]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return ""


class MarketContentAgent:
    def __init__(
        self,
        sources: List[ContentSource],
        summarizer: Summarizer,
        state_path: str = "state.json",
    ):
        self.sources = sources
        self.summarizer = summarizer
        self.state_path = state_path
        self.state: Dict = self._load_state()

    def _load_state(self) -> Dict:
        if not os.path.exists(self.state_path):
            return {}
        with open(self.state_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_state(self):
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    def _source_key(self, source: ContentSource) -> str:
        from youtube_source import YouTubeChannelSource  # local import to avoid cycles

        if isinstance(source, YouTubeChannelSource):
            return f"youtube:{source.channel_id}"
        # For future platforms, define similar keys
        return f"source:{id(source)}"

    def run(self):
        """
        - For each source:
          - load last_state for that source
          - fetch new items
          - summarize each
          - print or store the summary
          - update state
        """
        for source in self.sources:
            source_key = self._source_key(source)
            last_state = self.state.get(source_key, None)

            print(f"\n=== Checking new content for {source_key} ===")
            new_items, new_state = source.fetch_new_items(last_state)

            if not new_items:
                print("No new items.")
            else:
                # Sort oldest → newest before summarizing
                new_items.sort(key=lambda x: x.published_at)
                for item in new_items:
                    print(f"\n--- New item: {item.title} ({item.url}) ---")
                    summary = self.summarizer.summarize(item)
                    print(summary)
                    print("\n" + "=" * 80)

            self.state[source_key] = new_state

        self._save_state()

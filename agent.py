from __future__ import annotations

import json
import os
from typing import List, Dict

from interfaces import ContentSource, Summarizer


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

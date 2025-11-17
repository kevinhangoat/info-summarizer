from __future__ import annotations

from typing import List, Dict, Optional, Tuple

from content_models import ContentItem
from interfaces import ContentSource


class RedditSource(ContentSource):
    """
    Example skeleton showing how you'd extend to another platform.

    You'd implement:
      - API calls to fetch new posts from desired subreddits/users
      - Convert them to ContentItem objects
    """

    def __init__(self, subreddit: str):
        self.subreddit = subreddit

    def fetch_new_items(
        self,
        last_state: Optional[Dict],
    ) -> Tuple[List[ContentItem], Dict]:
        # TODO: implement Reddit API logic here
        # 1. Use last_state (e.g. last_post_id or last_created_utc)
        # 2. Call Reddit API (via PRAW or direct HTTP)
        # 3. Build ContentItem list
        # 4. Return items + new_state
        return [], last_state or {}

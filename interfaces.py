from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple

from content_models import ContentItem


class ContentSource(ABC):
    """Base class for any content platform (YouTube, Reddit, etc.)."""

    @abstractmethod
    def fetch_new_items(
        self,
        last_state: Optional[Dict],
    ) -> Tuple[List[ContentItem], Dict]:
        """
        Fetch new content items since last_state.

        Returns:
            items: list of new ContentItem objects
            new_state: updated state dict to persist for the next run
        """
        raise NotImplementedError


class Summarizer(ABC):
    """Base class for summarizing text content."""

    @abstractmethod
    def summarize(self, item: ContentItem) -> str:
        raise NotImplementedError

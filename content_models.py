from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional


@dataclass
class ContentItem:
    """Standard representation of any piece of content (video, post, etc.)."""
    id: str
    title: str
    url: str
    creator: str
    platform: str
    published_at: datetime
    text: str  # Full transcript / post text
    metadata: Optional[Dict] = None

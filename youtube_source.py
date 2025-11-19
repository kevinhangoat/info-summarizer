from __future__ import annotations

from datetime import datetime, timezone
from lib2to3.pgen2.parse import ParseError
from typing import List, Dict, Optional, Tuple

from googleapiclient.discovery import build
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
)

from youtube_transcript_api import YouTubeTranscriptApi
ytt_api = YouTubeTranscriptApi()


from content_models import ContentItem
from interfaces import ContentSource


class YouTubeChannelSource(ContentSource):
    """
    Fetches new videos + transcripts for a single YouTube channel.
    Uses:
      - YouTube Data API to find recent videos
      - youtube-transcript-api to get transcripts
    """

    def __init__(
        self,
        channel_id: str,
        channel_name: str,
        api_key: str,
        max_videos_per_run: int = 3,
    ):
        self.channel_id = channel_id
        self.channel_name = channel_name
        self.youtube = build("youtube", "v3", developerKey=api_key)
        self.max_videos_per_run = max_videos_per_run

    @staticmethod
    def _iso_to_dt(s: str) -> datetime:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    
    def fetch_video_details(self, video_id: str) -> Optional[ContentItem]:
        """
        Fetch video details for a single video ID.
        """
        request = self.youtube.videos().list(
            part="snippet,contentDetails",
            id=video_id,
        )
        response = request.execute()

        items = response.get("items", [])
        if not items:
            return None

        item = items[0]
        snippet = item["snippet"]
        published_at_str = snippet["publishedAt"]
        published_at = self._iso_to_dt(published_at_str)
        title = snippet["title"]
        url = f"https://www.youtube.com/watch?v={video_id}"

        transcript_text = self._get_transcript_text(video_id)
        if not transcript_text:
            return None

        content_item = ContentItem(
            id=video_id,
            title=title,
            url=url,
            creator=self.channel_name,
            platform="youtube",
            published_at=published_at,
            text=transcript_text,
            metadata={"published_at_raw": published_at_str},
        )
        return content_item
    
    def fetch_new_items(
        self,
        last_state: Optional[Dict],
    ) -> Tuple[List[ContentItem], Dict]:
        """
        last_state structure (per channel):
        {
            "last_published_at": "2025-11-15T10:30:00Z"
        }
        """
        last_published_at = None
        if last_state and "last_published_at" in last_state:
            last_published_at = self._iso_to_dt(last_state["last_published_at"])

        search_request = self.youtube.search().list(
            part="snippet",
            channelId=self.channel_id,
            order="date",
            type="video",
            maxResults=self.max_videos_per_run,
        )
        search_response = search_request.execute()

        new_items: List[ContentItem] = []
        newest_timestamp_seen: Optional[datetime] = last_published_at

        for item in search_response.get("items", []):
            video_id = item["id"]["videoId"]
            snippet = item["snippet"]
            published_at_str = snippet["publishedAt"]
            published_at = self._iso_to_dt(published_at_str)

            if last_published_at and published_at <= last_published_at:
                continue

            title = snippet["title"]
            url = f"https://www.youtube.com/watch?v={video_id}"

            transcript_text = self._get_transcript_text(video_id)
            if not transcript_text:
                # No transcript available; skip
                continue

            content_item = ContentItem(
                id=video_id,
                title=title,
                url=url,
                creator=self.channel_name,
                platform="youtube",
                published_at=published_at,
                text=transcript_text,
                metadata={"published_at_raw": published_at_str},
            )
            new_items.append(content_item)

            if not newest_timestamp_seen or published_at > newest_timestamp_seen:
                newest_timestamp_seen = published_at

        new_state = last_state or {}
        if newest_timestamp_seen:
            new_state["last_published_at"] = (
                newest_timestamp_seen.replace(tzinfo=timezone.utc)
                .isoformat()
                .replace("+00:00", "Z")
            )

        return new_items, new_state

    def _get_transcript_text(self, video_id: str) -> Optional[str]:
        """
        Fetch the transcript for a video and return as a single string.
        Uses youtube-transcript-api.
        """ 

        ytt_api = YouTubeTranscriptApi()
        transcript = ytt_api.fetch(video_id)
        
        texts = []
        for chunk in transcript:
            text = chunk.text
            if text:
                texts.append(text)
        if not texts:
            print(f"[INFO] Empty transcript text for {video_id}")
            return None

        return " ".join(texts)
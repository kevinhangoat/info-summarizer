from __future__ import annotations

from openai import OpenAI

from content_models import ContentItem
from interfaces import Summarizer


class OpenAISummarizer(Summarizer):
    """
    Uses OpenAI Chat Completions API to summarize trading-related content.
    """

    def __init__(self, model: str = "gpt-4.1-mini"):
        self.client = OpenAI()
        self.model = model

    def summarize(self, item: ContentItem) -> str:
        system_prompt = (
            "You are a trading assistant. You read transcripts from trading and macro "
            "YouTube videos. Summarize them for a busy trader.\n\n"
            "Your summary MUST be structured as:\n"
            "1. Market Outlook (bullish/bearish/neutral on major assets: FX pairs, indices, commodities, crypto)\n"
            "2. Key Arguments & Reasoning\n"
            "3. Specific Trade Ideas (pairs, direction, approximate levels, time horizon)\n"
            "4. Risk Warnings / Caveats\n\n"
            "Be concise but informative. Ignore chit-chat and focus on market views."
        )

        user_prompt = (
            f"Title: {item.title}\n"
            f"Creator: {item.creator} on {item.platform}\n"
            f"URL: {item.url}\n\n"
            f"Transcript:\n{item.text}\n\n"
            "Now produce the summary in the required format."
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        return response.choices[0].message.content.strip()

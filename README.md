# YouTuber Agent

This is a small tool that checks a list of YouTube trading channels, pulls new videos, extracts transcripts, and summarizes them using OpenAI. The idea is simple: I want quick market takeaways without watching every video myself.

## What it does

- Checks selected YouTube channels using the YouTube Data API  
- Fetches video transcripts (or uses Whisper if subtitles aren’t available)  
- Sends the text to OpenAI and returns a short trading-focused summary  
- Remembers which videos were already processed  
- Easy to extend to other platforms (Reddit, Instagram, Threads, etc.)


## Add channels to channels.json:


[
  { "name": "Trader A", "channel_id": "UCxxxxxxx", "max_videos_per_run": 3 }
]

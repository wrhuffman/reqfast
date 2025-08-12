from googleapiclient.discovery import build
from config import YOUTUBE_API_KEY

from lib.basic_util import remove_links_and_emails


class YouTubeClient:
    def __init__(self):
        self.youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    def search_videos(self, query, max_results=25):
        search_response = (
            self.youtube.search()
            .list(q=query, type="video", part="id,snippet", maxResults=max_results)
            .execute()
        )

        results = []
        channel_ids = set()
        for item in search_response.get("items", []):
            # Skip items that don't have a videoId
            if "videoId" not in item.get("id", {}):
                continue

            video_id = item["id"]["videoId"]
            snippet = item["snippet"]
            title = snippet["title"]
            description = snippet["description"]
            channel_title = snippet["channelTitle"]
            channel_id = snippet["channelId"]
            channel_ids.add(channel_id)

            results.append((video_id, title, description, channel_title, channel_id))

        channel_descriptions = self.get_channel_descriptions(channel_ids)

        # Remove links and emails from channel descriptions
        channel_descriptions = {
            k: remove_links_and_emails(v) for k, v in channel_descriptions.items()
        }

        final_results = []
        for video_id, title, description, channel_title, channel_id in results:
            channel_description = channel_descriptions.get(channel_id, "")
            final_results.append(
                (video_id, title, description, channel_title, channel_description)
            )

        return final_results

    def get_channel_descriptions(self, channel_ids):
        channel_response = (
            self.youtube.channels()
            .list(part="snippet", id=",".join(channel_ids))
            .execute()
        )

        return {
            item["id"]: item["snippet"]["description"]
            for item in channel_response.get("items", [])
        }


# Usage example
if __name__ == "__main__":
    client = YouTubeClient()
    results = client.search_videos("Python programming")

    # Print the results
    for video_id, title, description, channel_title, channel_description in results:
        print(f"Video ID: {video_id}")
        print(f"Title: {title}")
        print(f"Description: {description}")
        print(f"Channel Title: {channel_title}")
        print(f"Channel Description: {channel_description}")
        print("-" * 50)

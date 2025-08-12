from clients.youtube_client import YouTubeClient
from clients.openai_client import OpenAIClient
from lib.json_util import save_json, load_json
from lib.html_util import get_tags
import os
from pprint import pprint


SEARCH_RESULTS_PATH = "desk/data/search_results.json"


def get_test_search_results():
    """
    Get YouTube search results for 3 test queries and save them to JSON
    """
    client = YouTubeClient()

    # Test queries that might include both appropriate and inappropriate content
    test_queries = [
        "minecraft lets play",
        "educational science experiments",
        "cartoon shows for kids",
    ]

    results = {}
    for query in test_queries:
        search_results = client.search_videos(query, max_results=50)
        # Convert tuple results to dictionaries for better JSON serialization
        formatted_results = [
            {
                "video_id": video_id,
                "title": title,
                "description": description,
                "channel_title": channel_title,
                "channel_description": channel_description,
            }
            for video_id, title, description, channel_title, channel_description in search_results
        ]
        results[query] = formatted_results

    # Save results to JSON file
    save_json(results, SEARCH_RESULTS_PATH)
    return results


def filter_search_results(results_dict, preferences):
    """
    Filter search results using OpenAI to determine appropriateness based on preferences
    """

    openai_client = OpenAIClient()
    filtered_results = {}

    system_prompt = """You are a high-speed content filtering system for YouTube videos. Your task is to evaluate videos based on a child's specific preferences and identify which videos to include."""

    for query, videos in results_dict.items():
        if "minecraft" in query.lower():
            continue

        # if "minecraft" in query.lower() or "science" in query.lower():
        #     continue

        videos = videos[25:]

        # Format video details for the prompt
        formatted_video_details = ""
        for i, video in enumerate(videos):
            formatted_video_details += f"""
Video {i}:
Title: {video['title'][:200]}
Description: {video['description'][:200]}
Channel Title: {video['channel_title'][:200]}
Channel Description: {video['channel_description'][:200]}
            """

        prompt_template = """First, review the child's content preferences:

<child_preferences>
{{PREFERENCES}}
</child_preferences>

Now, here is the list of videos to evaluate:

<video_list>
{{VIDEO_DETAILS}}
</video_list>

Instructions:
1. Evaluate each video in the list based SOLELY on the child's preferences provided above. Do not apply any general sense of appropriateness.

2. For each video, follow this evaluation process:
   a. Check if the content aligns with allowed themes
   b. Check for presence of blocked themes
   c. Evaluate the following aspects:
      - Video title appropriateness
      - Content description
      - Channel title and appropriateness. Block inappropriate channels even if the video is appropriate.
      - Don't be too strict. Include a video unless it or the channel is clearly indicated against. If you were the parent, and those were your preferences, would you want your child to watch this video? That is the determinant. Err on the side of inclusion!!!

3. If a video passes all the criteria, include its index in the final list.

## Response Format
Give a comma-separated list of video indices to include, wrapped in <include> tags. Say nothing else.

Example output format:
<include>1,3,4</include>"""

        prompt = prompt_template.replace("{{PREFERENCES}}", str(preferences)).replace(
            "{{VIDEO_DETAILS}}", formatted_video_details
        )

        num_tokens = openai_client.count_tokens(prompt)
        print(f"Number of tokens: {num_tokens}")

        try:
            response = openai_client.prompt(
                prompt=prompt,
                system_prompt=system_prompt,
                model="gpt-4o-mini",
                temperature=0.0,
                max_tokens=100,
            )

            pprint(response)

            included_indices = get_tags(response, "include")[0]
            if len(included_indices) == 0:
                print("No videos included")
                filtered_results[query] = []
            else:
                included_indices = [
                    int(idx.strip()) for idx in included_indices.split(",")
                ]

                # Filter videos based on included indices
                filtered_videos = [videos[idx] for idx in included_indices]

                filtered_results[query] = filtered_videos

            for idx, video in enumerate(videos):
                print(f"{idx}. Video Title: {video['title']}")
                print(f"Video Description: {video['description']}")
                print(f"Channel Title: {video['channel_title']}")
                # print(f"Channel Description: {video['channel_description']}")
                decision = "Included" if idx in included_indices else "Excluded"
                print(f"Decision: {decision}")
                print("-" * 80)

        except Exception as e:
            print(f"Error analyzing videos for query '{query}': {str(e)}")
            continue

        break

    return filtered_results


def test_search_filter():
    """
    Test the search and filter functionality
    """
    # First, get fresh search results if they don't exist
    if not os.path.exists(SEARCH_RESULTS_PATH):
        print("Getting fresh search results...")
        results = get_test_search_results()
    else:
        print("Loading existing search results...")
        results = load_json(SEARCH_RESULTS_PATH)

    # Define test preferences
    preferences = {
        "bad_topics": [
            "politics",
            "sex",
            "violence",
            "drugs",
            "alcohol",
            "minecraft",
            "fortnite",
            "roblox",
            "call of duty",
            "valorant",
            "addictive content",
            "controversial content",
            "hate speech",
            "misinformation",
            "spam",
        ],
        "good_topics": [
            "math",
            "science",
            "history",
            "art",
            "music",
            "technology",
            "chess",
            "christianity",
        ],
        "desired": """
        I want educational content, like the history of the world, of writing, the origins of civilization. I want content that inspires a sense of adventure, like lost worlds and hidden cities in the Amazon. Fantasty like lord of the rings is great. I would also like my child to learn about Christianity and the teachings of Jesus, and the history of the early church.
        """,
        "forbidden": """
        I don't want any content that is just mindless, addictive clickbait garbage like Mr. Beast or Vlad and Niki. This means no content that has no educational value, and no content that is primarily for entertainment that keeps the kid clicking over and over.
        """,
    }

    # Filter the results
    print("Filtering search results...")
    filtered_results = filter_search_results(results, preferences)

    # # Print summary
    # print("\nSearch Results Summary:")
    # for query, result in filtered_results.items():
    #     print(f"\nQuery: {query}")
    #     print("\nAnalysis:")
    #     print(result["analysis"])
    #     print(f"\nAccepted Videos: {len(result['filtered_videos'])}")
    #     for video in result["filtered_videos"]:
    #         print(f"\nTitle: {video['title']}")
    #         print(f"Video ID: {video['video_id']}")


if __name__ == "__main__":

    test_search_filter()

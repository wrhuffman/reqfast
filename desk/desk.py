import os
from pprint import pprint

from clients.supabase_client import SupabaseClient
from clients.openai_client import OpenAIClient
from clients.youtube_client import YouTubeClient
from lib.html_util import get_tags


supabase_client = SupabaseClient()
openai_client = OpenAIClient()
youtube_client = YouTubeClient()
profile_id = "94862035-3cc3-4726-bbf6-4b822ab61b94"


def make_sample_kids():

    preferences = {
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
        "general guidance": """I want educational content, like the history of the world, of writing, the origins of civilization. I want content that inspires a sense of adventure, like lost worlds and hidden cities in the Amazon. Fantasty like lord of the rings is great. I don't want any content that is just mindless, addictive clickbait garbage like Mr. Beast or Vlad and Niki. The content has to be pithy and educational. I would also like my child to learn about Christianity and the teachings of Jesus, and the history of the early church.""",
    }

    # Verify profile exists
    profile = (
        supabase_client.supabase.table("profiles")
        .select("*")
        .eq("id", profile_id)
        .execute()
    )
    if not profile.data:
        print(f"Profile with ID {profile_id} not found!")
        exit(1)
    print("Found profile:", profile.data[0])

    # Create entries for both kids
    print("\nCreating Adam...")
    adam = supabase_client.create_kid(profile_id, "Adam", preferences)
    print("\nCreating Evelyn...")
    evelyn = supabase_client.create_kid(profile_id, "Evelyn", preferences)


def generate_queries(kid_id: str):

    # Get kid preferences
    preferences: dict = supabase_client.get_kid_preferences(kid_id)

    pprint(preferences)

    prompt = f"""
You are an expert YouTube video recommender tasked with helping a parent find engaging and appropriate content for their child. Your goal is to generate search queries that balance parental preferences with content that will captivate and educate the child.

Here are the parent's preferences for their child's viewing content:

<parental_preferences>
{preferences}
</parental_preferences>

Your task is to generate a list of 10 YouTube search queries that perfectly represent both what the parent wants the child to watch and what the child would find interesting. Be creative and consider fascinating, niche topics that have educational and spiritual value.

Please structure your response as follows:

1. Inside <idea_generation> tags:
   a) Analyze the themes and objectives in the parental preferences.
   b) List potential child interests based on these preferences.
   c) Categorize potential topics into:
      - Educational topics
      - Spiritually enriching topics
      - Fascinating topics for children
   d) Brainstorm at least 20 potential query ideas, numbering each one. Ensure these ideas are:
      - Slightly random or unexpected, but still appropriate
      - Niche or unique
      - Aligned with both parental preferences and child interests
      - Short and broad, so that their recommendations have some variance
      - Think of some interesting questions, like "do animals have a sense of humor?" or "why do all cultures have a 7 day week"?

2. In <queries> tags, list your 10 final search queries, separated by semicolons. Choose a diverse selection of queries that will provide a good mix of content for the child..

Example output structure (note that this is a structure example only, not content to be emulated):

<idea_generation>
[Your thorough analysis and brainstorming process here]
</idea_generation>

<queries>
Query 1; Query 2; Query 3; Query 4; Query 5; Query 6; Query 7; Query 8; Query 9; Query 10
</queries>

Remember to ensure that your final queries maximize adherence to parental preferences while also providing high educational and spiritual value, as well as fascination for the child. It's OK for the idea generation section to be quite long.
    """

    response = openai_client.prompt(
        prompt, model="gpt-4o-mini", max_tokens=2000, temperature=1.0
    )

    queries = get_tags(response, "queries")[0].split(";")

    return queries


def generate_suggested_videos(kid_ids: list[str]):
    # queries = generate_queries(kid_id)

    queries = [
        # Original Topics
        "How Light",
        "Why Do Leaves",
        "Bioluminescence",
        "The Science of Snowflakes",
        "How Do Ants",
        "The Secret Life of Mushrooms and Fungi",
        "What If the Earth",
        "The History of Inventions: From the Wheel to Wi-Fi",
        "How Do Video Games Work? The Basics of Game Design",
        "Self-Driving Cars",
        "3D Printing",
        "Drones",
        "The Future of Space",
        "Why did Mesopotamia",
        "The Silk Road",
        "Famous Mythical",
        "How Did People before",
        "The History of Pirates and Their Treasure Hunts",
        "chinese history",
        "What Would Happen If Everyone Recycled?",
        "Should Zoos Exist? Pros and Cons",
        "Is It Better to Be Smart or Kind?",
        "What Makes a Hero?",
        "Can Robots Have Feelings? Discussing AI Ethics",
        "What Are Exoplanets, and Could We Live There?",
        "The Life Cycle of a Star: From Birth to Supernova",
        "What Are Asteroids, Comets, and Meteors?",
        "Could There Be Life",
        "The Mystery of Black Holes",
        "How Do Cartoons Get Made? Animation Basics",
        "The Art of Origami: Folding Stories with Paper",
        "Writing Your Own Fairy Tale: Tips for Young Authors",
        "Exploring Famous Paintings: What Do They Mean?",
        "Creating Your Own Superhero",
        "How Does Your Brain Work? Exploring Memory and Emotions",
        "Why Do We Dream When We Sleep?",
        "The Science of Laughter: Why It's Good for You",
        "How Does Your Heart",
        "Why Do Earthquakes?",
        "What Makes the Northern Lights",
        "How Do Coral Reefs",
        "What Causes Tides in the Ocean?",
        # Added Topics on Ancient Civilizations
        "What Was Life Like for Kids in Ancient Egypt?",
        "Who Were the Pharaohs, and Why Were They Important?",
        "Why Did Ancient Egyptians",
        "How Did Ancient Egyptians",
        "What Did People Eat",
        "Who Was Cleopatra, and Why Is She Famous?",
        "What Was Daily Life Like in",
        "How Did Invent",
        "Who Were the Gods and Goddesses of Ancient Greece?",
        "What Was It Like to Live in",
        "How Did the Inca",
        "What Was the Great",
        "Who Was Confucius",
        # Stimulating New What-If Scenarios
        "What If You Could Travel",
        "What If You Found a Treasure",
        "What If You Could Talk to a Pharaoh or Emperor for a Day? What Would You Ask Them?",
        "What If You Could Build",
        "How do computers work? For kids",
        "AI tools and explanations for kids",
        "what if sauron got the ring back",
        "what if you could control magnetism",
        "what if you could fly",
        "what if you could time travel",
        "what if you could change history",
        "why is the sky blue",
        "why do we have countries",
        "why do we have money",
    ]

    # # First clear existing suggested videos for this kid
    # supabase_client.supabase.table("suggested_videos").delete().eq(
    #     "kid_id", kid_id
    # ).execute()

    # Fetch and store new suggested videos
    counter = 0
    for query in queries:
        # Get 25 videos per query
        videos = youtube_client.search_videos(query, max_results=25)
        counter += len(videos)

        for kid_id in kid_ids:
            video_docs = []
            for (
                video_id,
                title,
                description,
                channel_title,
                channel_description,
            ) in videos:
                video_docs.append(
                    {
                        "kid_id": kid_id,
                        "video_id": video_id,
                        "title": title,
                        "description": description,
                    }
                )

            # Insert all videos in batches
            if video_docs:
                supabase_client.supabase.table("suggested_videos").upsert(
                    video_docs, on_conflict="kid_id,video_id"
                ).execute()

    return counter


if __name__ == "__main__":
    kids = supabase_client.get_kids_by_profile_id(profile_id)

    kid_ids = [kid["id"] for kid in kids]

    print(f"\nGenerating suggested videos...")
    video_count = generate_suggested_videos(kid_ids)
    print(f"Added {video_count} suggested videos for {kid_ids}")

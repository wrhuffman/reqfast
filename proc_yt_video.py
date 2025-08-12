import os
import math
from yt_dlp import YoutubeDL
from pydub import AudioSegment
from clients.openai_client import OpenAIClient
from clients.anthropic_client import AnthropicClient


def download_audio(url, output_path):
    """
    Download audio from a YouTube video using yt-dlp.
    """
    if os.path.exists(output_path):
        print("Using cached audio...")
        return

    print("Downloading audio from YouTube...")
    ydl_opts = {
        "format": "bestaudio/best",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "outtmpl": output_path[:-4],  # Remove .mp3 extension as yt-dlp adds it
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    print("Audio download complete.")


def split_audio(audio_path, chunk_duration_ms=1200000):
    """
    Split an audio file into chunks of specified duration.
    Default chunk duration is 20 minutes (1,200,000 milliseconds).
    """
    audio = AudioSegment.from_mp3(audio_path)
    chunks = []

    total_duration = len(audio)
    chunk_count = math.ceil(total_duration / chunk_duration_ms)

    for i in range(chunk_count):
        start = i * chunk_duration_ms
        end = min((i + 1) * chunk_duration_ms, total_duration)
        chunk = audio[start:end]

        chunk_path = f"{audio_path[:-4]}_chunk_{i}.mp3"
        chunk.export(chunk_path, format="mp3")
        chunks.append(chunk_path)

    return chunks


def transcribe_audio(audio_path, transcription_path):
    """
    Transcribe the audio using OpenAIClient.
    If the file is longer than 25MB, split it into chunks and transcribe piecewise.
    """
    if os.path.exists(transcription_path):
        print("Using cached transcription...")
        with open(transcription_path, "r") as f:
            return f.read()

    client = OpenAIClient()

    # Check file size in bytes
    file_size = os.path.getsize(audio_path)
    max_size = 25 * 1024 * 1024  # 25MB

    if file_size > max_size:
        print("Audio file too large, splitting into chunks...")
        chunks = split_audio(audio_path)
        transcript = ""

        for i, chunk_path in enumerate(chunks):
            print(f"Transcribing chunk {i+1}/{len(chunks)}...")
            chunk_transcript = client.transcribe_audio(chunk_path)
            transcript += chunk_transcript + " "

            # Remove the chunk file after use
            os.remove(chunk_path)
    else:
        transcript = client.transcribe_audio(audio_path)

    # Cache the transcription
    with open(transcription_path, "w") as f:
        f.write(transcript)

    return transcript


def get_video_id(url):
    """Extract video ID from YouTube URL."""
    if "youtu.be" in url:
        return url.split("/")[-1]
    elif "youtube.com" in url:
        return url.split("v=")[1].split("&")[0]
    else:
        raise ValueError("Invalid YouTube URL")


def generate_requirements(transcript):
    """
    Use Claude to generate project requirements from the transcript.
    """
    print("Generating project requirements with Claude...")

    client = AnthropicClient()
    prompt = f"""Based on this transcript from a project discussion, generate comprehensive project requirements and next steps in markdown format. 
    Include sections for:
    - Overview
    - Core Features
    - Technical Requirements
    - User Interface Requirements
    - Actionable Next Steps
    - Additional Notes/Constraints
    
    Here's the transcript:
    {transcript}
    """

    response = client.prompt(
        text=prompt,
        model="sonnet",  # Using the shorthand model name
        max_tokens=4000,
        temperature=0.2,
    )

    return response


def main():
    # Get YouTube URL from user
    url = input("Enter YouTube video URL: ")

    # Create output directory if it doesn't exist
    output_dir = "youtube_transcripts"
    os.makedirs(output_dir, exist_ok=True)

    # Generate file paths
    video_id = get_video_id(url)
    audio_path = os.path.join(output_dir, f"{video_id}.mp3")
    transcription_path = os.path.join(output_dir, f"{video_id}_transcript.txt")
    requirements_path = os.path.join(output_dir, f"{video_id}_requirements.md")

    # Download audio
    download_audio(url, audio_path)

    # Transcribe audio
    transcript = transcribe_audio(audio_path, transcription_path)

    # Generate requirements if they don't exist
    if not os.path.exists(requirements_path):
        print("\nGenerating project requirements...")
        requirements = generate_requirements(transcript)

        # Save requirements to markdown file
        with open(requirements_path, "w") as f:
            f.write(requirements)
        print(f"Requirements saved to: {requirements_path}")
    else:
        print(f"\nUsing existing requirements from: {requirements_path}")

    print("\nProcess complete!")
    print("Files generated:")
    print(f"- Transcript: {transcription_path}")
    print(f"- Requirements: {requirements_path}")


if __name__ == "__main__":
    main()

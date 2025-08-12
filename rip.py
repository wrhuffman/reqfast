import os
import math
from pprint import pprint
from pydub import AudioSegment
import simpleaudio as sa

from clients.openai_client import OpenAIClient


def extract_audio(input_path, audio_path):
    """
    Extract audio from the input file using pydub.
    Note: This assumes that the input file format is supported by pydub.
    """
    if os.path.exists(audio_path):
        print("Using cached audio...")
        return

    print("Extracting audio using pydub...")
    # Let pydub automatically detect the file type (e.g., mp4)
    audio = AudioSegment.from_file(input_path)
    audio.export(audio_path, format="mp3")
    print("Audio extraction complete.")


def get_transcription_path(input_path):
    """Generate a path for the transcription file based on input file path."""
    base_path = os.path.splitext(input_path)[0]
    return f"{base_path}_transcript.txt"


def split_audio(audio_path, chunk_duration_ms=1200000):
    """
    Split an audio file (MP3) into chunks of specified duration.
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
    Cached transcription is used if available.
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


def summarize_transcript(transcript_text):
    """
    Generate a concise summary of project requirements based on the transcript.
    """
    print("Generating summary of project requirements...")
    prompt = (
        "Based on the following transcript, generate comprehensive notes summarizing the project requirements:\n\n"
        + transcript_text
    )
    response = OpenAIClient().prompt(
        prompt=prompt,
        model="gpt-4o-mini",
        temperature=0.2,
        max_tokens=10000,
    )
    summary = response
    print("Summary generation complete.")
    return summary


def play_audio(audio_path):
    """
    Play the given audio file using simpleaudio.
    This function loads the MP3 file via pydub, then plays the raw audio data.
    """
    print("Playing audio...")
    audio = AudioSegment.from_mp3(audio_path)
    play_obj = sa.play_buffer(
        audio.raw_data,
        num_channels=audio.channels,
        bytes_per_sample=audio.sample_width,
        sample_rate=audio.frame_rate,
    )
    play_obj.wait_done()


def main():
    input_path = (
        "/Users/warren/Downloads/Website Build-20250209_134455-Meeting Recording.mp4"
    )
    audio_path = input_path.replace(".mp4", ".mp3")
    transcription_path = get_transcription_path(input_path)

    # Step 1: Extract audio from the input file using pydub
    extract_audio(input_path, audio_path)

    # (Optional) Play the extracted audio to verify the output
    # play_audio(audio_path)

    # Step 2: Transcribe the extracted audio using OpenAI Whisper via OpenAIClient
    transcript = transcribe_audio(audio_path, transcription_path)

    N_tokens = OpenAIClient().count_tokens(transcript)
    print(f"Number of tokens in transcript: {N_tokens}")

    # Step 3: Generate a summary of the transcript for project requirements
    summary = summarize_transcript(transcript)

    print("\nFinal Summary of Project Requirements:")
    pprint(summary)


if __name__ == "__main__":
    main()

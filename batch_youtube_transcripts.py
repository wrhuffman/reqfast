import os
import sys
from proc_yt_video import download_audio, transcribe_audio, get_video_id


def process_youtube_urls(urls, output_dir="youtube_transcripts"):
    """
    Process a list of YouTube URLs and extract transcripts for each.

    Args:
        urls (list): List of YouTube URLs
        output_dir (str): Directory to save transcripts and audio files

    Returns:
        dict: Dictionary with video_id as key and transcript_path as value
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    results = {}
    failed_urls = []

    for i, url in enumerate(urls, 1):
        print(f"\n{'='*60}")
        print(f"Processing video {i}/{len(urls)}: {url}")
        print(f"{'='*60}")

        try:
            # Extract video ID and generate file paths
            video_id = get_video_id(url)
            audio_path = os.path.join(output_dir, f"{video_id}.mp3")
            transcription_path = os.path.join(output_dir, f"{video_id}_transcript.txt")

            # Check if transcript already exists
            if os.path.exists(transcription_path):
                print(f"Transcript already exists for video {video_id}, skipping...")
                results[video_id] = transcription_path
                continue

            # Download audio
            print(f"Step 1: Downloading audio for video {video_id}...")
            download_audio(url, audio_path)

            # Transcribe audio
            print(f"Step 2: Transcribing audio for video {video_id}...")
            transcript = transcribe_audio(audio_path, transcription_path)

            results[video_id] = transcription_path
            print(f"✅ Successfully processed video {video_id}")
            print(f"   - Transcript saved to: {transcription_path}")

        except Exception as e:
            print(f"❌ Failed to process {url}: {str(e)}")
            failed_urls.append(url)
            continue

    # Summary
    print(f"\n{'='*60}")
    print("PROCESSING SUMMARY")
    print(f"{'='*60}")
    print(f"Total URLs processed: {len(urls)}")
    print(f"Successful: {len(results)}")
    print(f"Failed: {len(failed_urls)}")

    if failed_urls:
        print(f"\nFailed URLs:")
        for url in failed_urls:
            print(f"  - {url}")

    if results:
        print(f"\nGenerated transcripts:")
        for video_id, transcript_path in results.items():
            print(f"  - {video_id}: {transcript_path}")

    return results


def read_urls_from_file(file_path):
    """
    Read YouTube URLs from a text file (one URL per line).

    Args:
        file_path (str): Path to file containing URLs

    Returns:
        list: List of URLs
    """
    urls = []
    try:
        with open(file_path, "r") as f:
            for line in f:
                url = line.strip()
                if url and (url.startswith("http") or url.startswith("www")):
                    urls.append(url)
        return urls
    except FileNotFoundError:
        print(f"Error: File {file_path} not found")
        return []


def main():
    """
    Main function that handles different input methods for YouTube URLs.
    """
    print("YouTube Batch Transcript Extractor")
    print("=" * 40)

    # Check command line arguments
    if len(sys.argv) > 1:
        # URLs provided from file
        file_path = sys.argv[1]
        print(f"Reading URLs from file: {file_path}")
        urls = read_urls_from_file(file_path)
        if not urls:
            print("No valid URLs found in file.")
            return
    else:
        # Interactive mode - get URLs from user input
        print("Enter YouTube URLs (one per line, press Enter twice when done):")
        urls = []
        while True:
            url = input().strip()
            if not url:
                break
            if url.startswith("http") or url.startswith("www"):
                urls.append(url)
            else:
                print(f"Invalid URL: {url}")

        if not urls:
            print("No valid URLs provided.")
            return

    print(f"\nFound {len(urls)} URLs to process:")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")

    # Confirm processing
    confirm = input(f"\nProceed with processing {len(urls)} videos? (y/N): ").lower()
    if confirm != "y":
        print("Processing cancelled.")
        return

    # Process the URLs
    results = process_youtube_urls(urls)

    print(
        f"\n🎉 Processing complete! Check the 'youtube_transcripts' directory for results."
    )


if __name__ == "__main__":
    main()

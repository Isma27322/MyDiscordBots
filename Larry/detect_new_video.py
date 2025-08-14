import os
import time
import googleapiclient.discovery
import googleapiclient.errors
from datetime import timedelta

def read_api_key():
  with open('../Tokens/APIkeys/YoutubeAPIKey.txt', 'r') as file:
    return file.read().strip()

# Replace with your API key and channel ID
API_KEY = read_api_key()

CHANNEL_ID = "UCyUFqqpJskoLfILYzyeIkWA"  # Example Channel ID

# Define the API service name and version
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"

def get_youtube_service_with_api_key():
    """Returns the YouTube Data API service object using an API key."""
    return googleapiclient.discovery.build(
        YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=API_KEY)

def get_channel_name(youtube, channel_id):
    """Retrieves the name of the YouTube channel."""
    try:
        request = youtube.channels().list(
            part="snippet",
            id=channel_id
        )
        response = request.execute()
        if response and "items" in response and len(response["items"]) > 0:
            return response["items"][0]["snippet"]["title"]
        else:
            return None
    except googleapiclient.errors.HttpError as e:
        print(f"An HTTP error occurred while fetching channel name: {e}")
        return None
    except Exception as e:
        print(f"An error occurred while fetching channel name: {e}")
        return None

def get_video_details(youtube, video_id):
    """Retrieves detailed information about a specific video."""
    try:
        request = youtube.videos().list(
            part="snippet,liveStreamingDetails,contentDetails",
            id=video_id
        )
        response = request.execute()
        if response and "items" in response and len(response["items"]) > 0:
            return response["items"][0]
        else:
            return None
    except googleapiclient.errors.HttpError as e:
        print(f"An HTTP error occurred while fetching video details: {e}")
        return None
    except Exception as e:
        print(f"An error occurred while fetching video details: {e}")
        return None

def get_latest_video_info(youtube, channel_id):
    """Retrieves the ID of the latest public video."""
    try:
        request = youtube.search().list(
            part="id",
            channelId=channel_id,
            order="date",
            type="video",
            maxResults=1
        )
        response = request.execute()
        if response and "items" in response and len(response["items"]) > 0:
            return response["items"][0]["id"]["videoId"]
        else:
            return None
    except googleapiclient.errors.HttpError as e:
        print(f"An HTTP error occurred while fetching latest video ID: {e}")
        return None
    except Exception as e:
        print(f"An error occurred while fetching latest video ID: {e}")
        return None

def parse_duration(duration_string):
    """Parses ISO 8601 duration string into a timedelta object."""
    import re
    pattern = re.compile(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?')
    match = pattern.match(duration_string)
    hours = int(match.group(1)) if match.group(1) else 0
    minutes = int(match.group(2)) if match.group(2) else 0
    seconds = int(match.group(3)) if match.group(3) else 0
    return timedelta(hours=hours, minutes=minutes, seconds=seconds)  # Use datetime.timedelta

def main():
    youtube = get_youtube_service_with_api_key()
    channel_name = get_channel_name(youtube, CHANNEL_ID)
    last_video_id = None

    if channel_name:
        print(f"Monitoring channel: {channel_name} ({CHANNEL_ID}) for the most recent video (with type) using API Key...")
    else:
        print(f"Monitoring channel with ID: {CHANNEL_ID} for the most recent video (with type) using API Key...")

    while True:
        latest_video_id = get_latest_video_info(youtube, CHANNEL_ID)

        if latest_video_id and latest_video_id != last_video_id:
            if last_video_id is not None:
                print("\n*** New video detected! ***")
            else:
                print("\n*** Initial latest video found ***")

            video_details = get_video_details(youtube, latest_video_id)
            if video_details:
                title = video_details["snippet"]["title"]
                video_url = f"https://www.youtube.com/watch?v={latest_video_id}"
                published_at = video_details["snippet"].get("publishedAt")
                live_broadcast_content = video_details.get("liveStreamingDetails")
                duration_raw = video_details["contentDetails"].get("duration")

                video_type = "video"
                if live_broadcast_content:
                    video_type = "live stream"
                elif duration_raw:
                    duration = parse_duration(duration_raw).total_seconds()
                    if duration <= 60:
                        video_type = "short"

                print(f"Type: {video_type}")
                print(f"Title: {title}")
                print(f"URL: {video_url}")
                print(f"Published At: {published_at}")
            else:
                print("Could not retrieve detailed information for the latest video.")

            last_video_id = latest_video_id

        elif latest_video_id is None:
            print("Could not retrieve the latest video ID. Please check your channel ID and API key.")

        # Check for the most recent video every 60 seconds (adjust as needed)
        time.sleep(60)

if __name__ == "__main__":
    main()

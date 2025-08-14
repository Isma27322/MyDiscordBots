import os
import googleapiclient.discovery
import googleapiclient.errors

def read_api_key():
  with open('../Tokens/APIkeys/YoutubeAPIKey.txt', 'r') as file:
    return file.read().strip()

# Replace with your API key and channel ID
API_KEY = read_api_key()
CHANNEL_ID = "UCyUFqqpJskoLfILYzyeIkWA"

# Define the API service name and version
YOUTUBE_API_SERVICE_NAME = "youtube"
YOUTUBE_API_VERSION = "v3"

def get_latest_video_details_with_api_key():
    try:
        youtube = googleapiclient.discovery.build(
            YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=API_KEY)

        # Retrieve the latest public videos from the channel's uploads playlist
        request = youtube.search().list(
            part="snippet",
            channelId=CHANNEL_ID,
            order="date",
            type="video",
            maxResults=1
        )
        response = request.execute()

        if response and "items" in response and len(response["items"]) > 0:
            latest_video = response["items"][0]
            video_id = latest_video["id"]["videoId"]
            video_title = latest_video["snippet"]["title"]
            video_url = f"https://www.youtube.com/watch?v={video_id}"

            # Get additional video details (membership status might not be available with API key)
            video_details_request = youtube.videos().list(
                part="status,snippet",
                id=video_id
            )
            video_details_response = video_details_request.execute()

            is_members_only = False
            # ... (Membership status logic - might not be directly accessible with API key) ...

            return {
                "title": video_title,
                "url": video_url,
                "is_members_only": is_members_only
            }
        else:
            return None

    except googleapiclient.errors.HttpError as e:
        print(f"An HTTP error occurred: {e}")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

if __name__ == "__main__":
    latest_video_info = get_latest_video_details_with_api_key()

    if latest_video_info:
        print("Latest Video Details:")
        print(f"Title: {latest_video_info['title']}")
        print(f"URL: {latest_video_info['url']}")
        print(f"Members Only: {latest_video_info['is_members_only']}")
    else:
        print(f"Could not retrieve the latest public video for channel ID: {CHANNEL_ID}")
        print("Please ensure the channel ID and API key are correct.")

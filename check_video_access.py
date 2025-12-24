from google import genai
from config import my_goog
from video_automation import check_video_access

# Setup client
client = genai.Client(api_key=my_goog)

# Check video access
print("Checking video generation access...")
has_video_access = check_video_access(client)

if not has_video_access:
    print("\nTo get video generation access:")
    print("1. Upgrade to a paid Google AI Studio plan")
    print("2. Or use Google Cloud Vertex AI")
    print("3. The storyboard and prompts can still be used with other video tools")
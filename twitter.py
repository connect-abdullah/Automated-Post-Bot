import requests, os
from requests_oauthlib import OAuth1
from dotenv import load_dotenv

load_dotenv()

# Replace with your real credentials
consumer_key = os.getenv("twitter_consumer_key")           # API Key
consumer_secret = os.getenv("twitter_consumer_secret")   # API Key Secret
access_token = os.getenv("twitter_access_token")      # Access Token
access_token_secret = os.getenv("twitter_access_token_secret")    # Access Token Secret
community = os.getenv("twitter_community")

def twitter(post: str):
    # Auth setup
    auth = OAuth1(
        consumer_key,
        consumer_secret,
        access_token,
        access_token_secret,
        signature_method='HMAC-SHA1',
        signature_type="AUTH_HEADER",
        force_include_body=True 
    )

    # Endpoint
    url = "https://api.twitter.com/2/tweets"
    
    # Try posting to community if community ID is provided
    if community:
        # First try with share_with_followers
        payload = {
            "text": post,
            "community_id": community,
            "share_with_followers": True
        }
        print(f"📍 Trying to post to community: {community} (with followers)")
        # print(f"📤 Payload: {payload}")
        
        response = requests.post(url, auth=auth, json=payload)
        
        # If that fails with 403, try without share_with_followers
        if response.status_code == 403 or response.status_code == 429:
            print("⚠️ Failed with followers, trying community-only...")
            payload = {
                "text": post,
                "community_id": community
            }
            # print(f"📤 New Payload: {payload}")
            response = requests.post(url, auth=auth, json=payload)
    else:
        payload = {
            "text": post
        }
        print("📍 Posting to general timeline")
        # print(f"📤 Payload: {payload}")
        response = requests.post(url, auth=auth, json=payload)

    if response.status_code == 201:
        print(f"✅ Twitter Post created successfully!")
        print(f"Response: {response.text}")
        return response.status_code
    elif response.status_code == 429:
        print(f"❌ Twitter Error: Too Many Requests: {response.status_code}, {response.text}")
        print("⏳ Rate limit exceeded. Please wait 15 minutes before trying again.")
        return response.status_code
    else:
        print(f"❌ Failed to post: {response.status_code}, {response.text}")
        return response.status_code
        
    
# print(response.request.headers)



# import requests

# bearer_token = "AAAAAAAAAAAAAAAAAAAAAOlN3wEAAAAAgYzcYXLCRURMNtC2Rf3Dlhbgz8Q%3DVvhNMgJ0Kk6M906ju5MfH5uMP2sUgfld95Ll835zbBLAjW6dSK"

# url = "https://api.twitter.com/2/tweets"
# payload = {
#     "text": "Oh, LangChain, are you the new hammer for every nail? 🔨\n\n-> Custom RAG often wins.\n-> Simplicity isn't stupidity—it's genius."
# }

# headers = {
#     "Authorization": f"Bearer {bearer_token}",
#     "Content-Type": "application/json"
# }

# response = requests.post(url, headers=headers, json=payload)
# print(response.status_code, response.json())

import requests, os
from dotenv import load_dotenv

load_dotenv()

urn = f"urn:li:person:{os.getenv("linkedin_unv")}"
access_token = os.getenv("linkedin_access_token")

def linkedin(post : str):
    url = "https://api.linkedin.com/v2/ugcPosts"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "author": urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": f"""{post}"""},
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 201:
        print("✅ LinkedIn Post created successfully!")
        return response.status_code
    else:
        print(f"❌ Failed to post: {response.status_code}, {response.text}")
        return response.status_code
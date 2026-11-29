# uploader.py
import os
import requests
from config import ZERNIO_API_KEY, ZERNIO_ACCOUNT_ID

BASE_URL = "https://zernio.com/api/v1"
HEADERS = {
    "Authorization": f"Bearer {ZERNIO_API_KEY}",
    "Content-Type": "application/json",
}

def _presign_upload(filename, content_type="video/mp4"):
    """Step 1: Get uploadUrl and publicUrl from Zernio."""
    url = f"{BASE_URL}/media/presign"
    payload = {
        "filename": filename,
        "contentType": content_type,
    }
    resp = requests.post(url, json=payload, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["uploadUrl"], data["publicUrl"]

def _put_file_to_storage(upload_url, file_path, content_type="video/mp4"):
    """Step 2: PUT the file directly to the storage URL."""
    with open(file_path, "rb") as f:
        # No Authorization header needed for the storage PUT
        resp = requests.put(
            upload_url,
            data=f,
            headers={"Content-Type": content_type},
            timeout=120,
        )
        resp.raise_for_status()

def _create_post(public_url, caption=""):
    """Step 3: Create a TikTok post using the publicUrl."""
    url = f"{BASE_URL}/posts"
    payload = {
        "content": caption,
        "mediaItems": [{"type": "video", "url": public_url}],
        "platforms": [{
            "platform": "tiktok",
            "accountId": ZERNIO_ACCOUNT_ID,
            "platformSpecificData": {
                "tiktokSettings": {
                    "privacy_level": "PUBLIC_TO_EVERYONE",
                    "allow_comment": True,
                    "allow_duet": True,
                    "allow_stitch": True,
                }
            }
        }],
        "publishNow": True,
    }
    resp = requests.post(url, json=payload, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.json()

def upload_video_to_tiktok(local_file_path, caption="Auto‑posted via bot"):
    """
    Full upload pipeline: presign → PUT → create post.
    Returns the post ID from Zernio.
    """
    filename = os.path.basename(local_file_path)
    upload_url, public_url = _presign_upload(filename)
    _put_file_to_storage(upload_url, local_file_path)
    post_response = _create_post(public_url, caption=caption)
    # The post ID is usually in response["post"]["_id"]
    return post_response.get("post", {}).get("_id")
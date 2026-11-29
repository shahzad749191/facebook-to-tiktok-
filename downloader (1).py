# downloader.py
import os
import json
import requests
from datetime import datetime
from config import (
    SOURCES, DOWNLOAD_DIR, UPLOADED_FILE, VIDEOS_PER_RUN,
    OMKAR_API_KEY, OMKAR_ENDPOINT
)

def _load_uploaded_ids():
    if os.path.exists(UPLOADED_FILE):
        with open(UPLOADED_FILE, "r") as f:
            return set(json.load(f))
    return set()

def _save_uploaded_ids(ids):
    with open(UPLOADED_FILE, "w") as f:
        json.dump(list(ids), f)

def _extract_username(profile_url):
    """Extracts the username from a Facebook profile URL."""
    # Handles URLs like https://www.facebook.com/username/reels/
    parts = [p for p in profile_url.split("/") if p]
    if "facebook.com" in parts:
        idx = parts.index("facebook.com")
        if idx + 1 < len(parts):
            return parts[idx + 1]
    return profile_url # Fallback

def fetch_latest_video_info(source_url):
    """
    Fetches video info from Omkar Cloud API for a Facebook profile.
    Returns a list of dicts with 'id', 'url' (direct download link), and 'title'.
    """
    username = _extract_username(source_url)
    headers = {"API-Key": OMKAR_API_KEY}
    params = {"profile": username}

    try:
        response = requests.get(OMKAR_ENDPOINT, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"   API request failed for {source_url}: {e}")
        return []

    videos_data = data.get("videos", [])
    if not videos_data:
        print(f"   API returned no videos for {source_url}")
        return []

    # Sort by published_at descending to get the newest first
    # The API may return them newest first, but this ensures it.
    try:
        videos_data.sort(key=lambda v: v.get("published_at", ""), reverse=True)
    except Exception:
        pass # If sort fails, rely on API order

    results = []
    for v in videos_data:
        vid_id = v.get("id")
        # Prefer HD link if available, else SD link
        download_url = v.get("video_hd_link") or v.get("video_sd_link")
        if not vid_id or not download_url:
            continue
        results.append({
            "id": vid_id,
            "url": download_url,
            "title": v.get("title", "Facebook Video")
        })
    return results

def download_video(video_url, video_id):
    """
    Downloads a video directly from the provided URL (e.g., an MP4 link).
    """
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    out_path = os.path.join(DOWNLOAD_DIR, f"{video_id}.mp4")
    if os.path.exists(out_path):
        return out_path

    print(f"   Downloading from: {video_url[:80]}...")
    try:
        # Stream the download to avoid loading the whole file into memory
        with requests.get(video_url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(out_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        return out_path
    except Exception as e:
        # Clean up partial file if download failed
        if os.path.exists(out_path):
            os.remove(out_path)
        raise e # Re-raise to be caught by main.py

def get_new_videos_to_download():
    uploaded = _load_uploaded_ids()

    for source in SOURCES:
        print(f"Checking source: {source}")
        all_videos = fetch_latest_video_info(source)

        for video in all_videos:
            if video["id"] not in uploaded:
                print(f"Found new video: {video['id']} – {video['title']}")
                return [video] # Return the first new video found

    return []

def mark_as_uploaded(video_id):
    ids = _load_uploaded_ids()
    ids.add(video_id)
    _save_uploaded_ids(ids)
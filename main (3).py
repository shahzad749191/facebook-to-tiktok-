# main.py
import time
import datetime
import os
from zoneinfo import ZoneInfo
from downloader import (
    get_new_videos_to_download,
    download_video,
    mark_as_uploaded,
)
from uploader import upload_video_to_tiktok
from config import SCHEDULE_TIMES

def job():
    print(f"[{datetime.datetime.now(ZoneInfo('Asia/Karachi'))}] Starting scheduled run...")
    videos = get_new_videos_to_download()
    if not videos:
        print("No new videos found. (All recent videos are already uploaded).")
        return

    for video in videos:
        vid_id = video["id"]
        print(f"Processing video ID: {vid_id} – {video['title']}")
        try:
            local_path = download_video(video["url"], vid_id)
            post_id = upload_video_to_tiktok(local_path, caption=video["title"])
            print(f"✅ Uploaded! Zernio post ID: {post_id}")
            mark_as_uploaded(vid_id)
            
            # Clean up to save disk space
            if os.path.exists(local_path):
                os.remove(local_path)
                
        except Exception as e:
            print(f"❌ Failed for {vid_id}: {e}")
    print("Run complete.\n")

def main():
    print("Bot started. Waiting for Pakistan Standard Time (PKT) schedule...")
    
    # Set the timezone to Pakistan
    PKT = ZoneInfo("Asia/Karachi")
    
    # REMOVED the job() call here so it doesn't post on restart.

    last_run_time = None

    while True:
        # Get current time in Pakistan
        now_pkt = datetime.datetime.now(PKT)
        current_time_str = now_pkt.strftime("%H:%M")
        current_date_str = now_pkt.strftime("%Y-%m-%d")

        # Check if the current time matches one of our scheduled times
        if current_time_str in SCHEDULE_TIMES:
            # Ensure we don't run multiple times in the same minute
            run_identifier = f"{current_date_str}_{current_time_str}"
            if last_run_time != run_identifier:
                job()
                last_run_time = run_identifier

        # Check the time every 30 seconds
        time.sleep(30)

if __name__ == "__main__":
    os.makedirs("./downloads", exist_ok=True)
    main()
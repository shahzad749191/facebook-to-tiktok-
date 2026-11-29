# config.py
# ------------------------------------------------------------
# ⚠️  KEEP THIS FILE PRIVATE – IT CONTAINS SECRETS
# ------------------------------------------------------------

ZERNIO_API_KEY = "sk_bf7668242de90c503882a235f774534160712e5c3d4e59b58a44d9aea27a57ff"  # Replace with your new key!
ZERNIO_ACCOUNT_ID = "6b083c3a6c1773240be121cb"

# NEW: Omkar Cloud Facebook Scraper API
OMKAR_API_KEY = "ok_0ffe50e920b43ae5297e53863568fa31"
OMKAR_ENDPOINT = "https://facebook-scraper.omkar.cloud/profiles/videos"

SOURCES = [
    "https://www.facebook.com/tummeinaurchai/reels/",
    "https://www.facebook.com/Tealovers222/reels/"
]

VIDEOS_PER_RUN = 1                    
DOWNLOAD_DIR = "./downloads"
UPLOADED_FILE = "uploaded.json"       

SCHEDULE_TIMES = ["08:04", "12:00", "15:00"]
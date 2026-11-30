import os
import io
import time
import random
import urllib.parse
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from moviepy.editor import VideoClip

IG_USER_ID = os.environ["IG_USER_ID"]
IG_ACCESS_TOKEN = os.environ["IG_ACCESS_TOKEN"]
WIDTH, HEIGHT = 1080, 1920
DURATION = 7.0
FPS = 24
VIDEO_FILE = "reel_output.mp4"

# 1. Fetch trending track from Instagram Audio API (Free)
def get_trending_track():
    url = f"https://facebook.com{IG_USER_ID}/ig_audio"
    params = {"access_token": IG_ACCESS_TOKEN}
    res = requests.get(url, params=params).json()
    
    tracks = res.get("data", [])
    if not tracks:
        raise Exception(f"No trending audio returned: {res}")
    
    chosen = random.choice(tracks[:10])
    return chosen["audio_id"], chosen.get("title", "Viral Vibe")

# 2. Generate 9:16 AI Character Image for FREE (No API key needed)
def generate_free_ai_character(song_title):
    prompts = [
        "cute 3D Pixar style Indian boy wearing neon headphones vibing to music in Mumbai rain, vibrant cinematic lighting, 9:16 vertical",
        "stylish 3D animated cool cat wearing sunglasses and gold chain dancing on a glowing stage, vibrant colors, 9:16 vertical",
        "aesthetic anime girl sitting by a train window at sunset listening to music, lo-fi vibes, masterpiece, 9:16 vertical",
        "futuristic cute mini robot DJ mixing music at a colorful neon party, 3D render, vibrant glow, 9:16 vertical"
    ]
    chosen_prompt = random.choice(prompts)
    encoded_prompt = urllib.parse.quote(chosen_prompt)
    seed = random.randint(1, 999999)
    
    image_url = f"https://pollinations.ai{encoded_prompt}?width=1080&height=1920&seed={seed}&nologo=true"
    response = requests.get(image_url, timeout=60)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content)).convert("RGB")

# 3. Animate the AI Character with Smooth Zoom & Beat Pulse
def create_animated_reel(base_img, song_title):
    def make_frame(t):
        beat_bounce = 0.015 * abs(np.sin(np.pi * t * 2.0))
        zoom = 1.0 + (0.12 * (t / DURATION)) + beat_bounce
        
        new_w = int(WIDTH * zoom)
        new_h = int(HEIGHT * zoom)
        resized = base_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        left = (new_w - WIDTH) // 2
        top = (new_h - HEIGHT) // 2
        frame = resized.crop((left, top, left + WIDTH, top + HEIGHT))

        enhancer = ImageEnhance.Brightness(frame)
        frame = enhancer.enhance(1.0 + beat_bounce * 1.5)

        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle((80, 1520, WIDTH - 80, 1660), radius=35, fill=(15, 20, 35))
        font = ImageFont.load_default()
        draw.text((140, 1575), f"VIBING TO: {song_title[:32].upper()}", fill=(0, 240, 255))

        return np.array(frame)

    clip = VideoClip(make_frame, duration=DURATION)
    clip.write_videofile(VIDEO_FILE, fps=FPS, codec="libx264", audio=False)

# 4. Upload MP4 to temporary free host so Instagram Graph API can read the URL
def get_public_video_url(filepath):
    with open(filepath, "rb") as f:
        res = requests.post("https://tmpfiles.org", files={"file": f}).json()
    raw_url = res["data"]["url"]
    return raw_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")

# 5. Publish to Instagram Reels (auto-shares to Viral Wala Vibe Facebook Page)
def post_reel(video_url, audio_id, song_title):
    create_url = f"https://facebook.com{IG_USER_ID}/media"
    caption = (
        f"Current mood: {song_title} 🎶🔥\n"
        f"Follow @viralwalavibe for daily trending beats & AI vibes! 🇮🇳✨\n\n"
        f"#ViralWalaVibe #TrendingReels #IndiaReels #AIVibes #ViralAudio"
    )
    payload = {
        "media_type": "REELS",
        "video_url": video_url,
        "audio_id": audio_id,
        "caption": caption,
        "share_to_feed": "true",
        "access_token": IG_ACCESS_TOKEN
    }
    container = requests.post(create_url, data=payload).json()
    creation_id = container.get("id")
    if not creation_id:
        raise Exception(f"Failed to create Reel container: {container}")

    time.sleep(25)

    publish_url = f"https://facebook.com{IG_USER_ID}/media_publish"
    pub_res = requests.post(publish_url, data={
        "creation_id": creation_id,
        "access_token": IG_ACCESS_TOKEN
    }).json()
    print("Published Reel successfully:", pub_res)

if __name__ == "__main__":
    audio_id, title = get_trending_track()
    print(f"Selected Trending Track: {title}")
    
    char_img = generate_free_ai_character(title)
    create_animated_reel(char_img, title)
    
    public_url = get_public_video_url(VIDEO_FILE)
    print(f"Temporary Public Video URL: {public_url}")
    
    post_reel(public_url, audio_id, title)


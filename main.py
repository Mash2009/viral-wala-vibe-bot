import os
import io
import time
import random
import urllib.parse
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from moviepy.editor import VideoClip
from moviepy.audio.AudioClip import AudioClip

IG_USER_ID = os.environ["IG_USER_ID"]
IG_ACCESS_TOKEN = os.environ["IG_ACCESS_TOKEN"]

WIDTH, HEIGHT = 1080, 1920
DURATION = 7.0
FPS = 24
VIDEO_FILE = "reel_output.mp4"

# 1. Pick a viral track vibe
def get_trending_track():
    fallback_vibes = [
        "Midnight Mumbai Lo-Fi",
        "Desi Bass Drop 2026",
        "Neon Rain Chill Beat",
        "Late Night Drive Vibes",
        "Cyber Phonk India"
    ]
    return random.choice(fallback_vibes)

# 2. Generate 9:16 AI Character Image (with stylized DJ fallback)
def generate_free_ai_character():
    prompts = [
        "cute 3D Pixar style Indian boy wearing neon headphones vibing to music in Mumbai rain, cinematic lighting, vertical",
        "stylish 3D animated cool cat wearing sunglasses and gold chain dancing on a glowing stage, vibrant colors, vertical",
        "aesthetic anime girl sitting by a train window at sunset listening to music, lo-fi vibes, masterpiece, vertical",
        "futuristic cute mini robot DJ mixing music at a colorful neon party, 3D render, vibrant glow, vertical"
    ]
    chosen_prompt = random.choice(prompts)
    encoded = urllib.parse.quote(chosen_prompt, safe="")
    seed = random.randint(1, 999999)

    base_host = "https://pollinations.ai"
    image_url = f"{base_host}/prompt/{encoded}?width=1080&height=1920&seed={seed}&nologo=true"

    for attempt in range(2):
        try:
            response = requests.get(image_url, timeout=45)
            if response.status_code == 200 and "image" in response.headers.get("Content-Type", ""):
                return Image.open(io.BytesIO(response.content)).convert("RGB")
        except Exception as e:
            print(f"Attempt {attempt+1} image fetch note: {e}")
        time.sleep(3)

    print("Rendering stylized neon DJ character artwork...")
    img = Image.new("RGB", (WIDTH, HEIGHT), (10, 14, 30))
    draw = ImageDraw.Draw(img)
    cx, cy = WIDTH // 2, HEIGHT // 2 - 80

    for r in range(440, 140, -45):
        col = (0, 235, 255) if (r // 45) % 2 == 0 else (255, 20, 147)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=10)

    draw.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), fill=(25, 32, 60), outline=(0, 240, 255), width=8)
    draw.rounded_rectangle((cx - 130, cy - 45, cx + 130, cy + 35), radius=35, fill=(255, 0, 128), outline=(255, 255, 255), width=4)
    draw.rounded_rectangle((cx - 215, cy - 90, cx - 155, cy + 70), radius=25, fill=(0, 240, 255))
    draw.rounded_rectangle((cx + 155, cy - 90, cx + 215, cy + 70), radius=25, fill=(0, 240, 255))
    draw.arc((cx - 195, cy - 225, cx + 195, cy + 140), start=180, end=360, fill=(0, 240, 255), width=18)
    return img

# 3. Generate a copyright-free electronic/lo-fi synth beat in Python
def build_synth_beat():
    def make_audio(t):
        t = np.asarray(t)
        beat_phase = (t * 2.0) % 1.0
        bass = 0.24 * np.exp(-beat_phase * 5.0) * np.sin(2 * np.pi * 65.41 * t)

        chord_phase = (t * 0.5) % 1.0
        pad = 0.11 * np.exp(-chord_phase * 1.5) * (
            np.sin(2 * np.pi * 261.63 * t) +
            np.sin(2 * np.pi * 329.63 * t) +
            np.sin(2 * np.pi * 392.00 * t)
        ) / 3.0

        hat_phase = (t * 4.0) % 1.0
        hat = 0.06 * np.exp(-hat_phase * 20.0) * np.sin(2 * np.pi * 1200.0 * t)

        mix = np.clip(bass + pad + hat, -0.95, 0.95)
        return np.column_stack([mix, mix])

    return AudioClip(make_audio, duration=DURATION, fps=44100)

# 4. Animate the AI Character with Smooth Zoom, Beat Pulse & Audio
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
        draw.rounded_rectangle((80, 1520, WIDTH - 80, 1660), radius=35, fill=(15, 20, 35), outline=(0, 240, 255), width=4)
        font = ImageFont.load_default()
        draw.text((140, 1575), f"VIRAL WALA VIBE  |  {song_title[:26].upper()}", fill=(0, 240, 255))

        return np.array(frame)

    clip = VideoClip(make_frame, duration=DURATION)
    clip = clip.set_audio(build_synth_beat())
    clip.write_videofile(VIDEO_FILE, fps=FPS, codec="libx264", audio_codec="aac")

# 5. Host MP4 via GitHub Releases (supports large MP4s & gives reliable HTTPS URL for Meta)
def get_public_video_url(filepath):
    gh_token = os.environ["GITHUB_TOKEN"]
    gh_repo = os.environ["GITHUB_REPOSITORY"]
    headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json"
    }    
    api_host = "https://api.github.com"

    # Delete previous temp release if it exists
    old_rel = requests.get(f"{api_host}/repos/{gh_repo}/releases/tags/temp-reel", headers=headers)
    if old_rel.status_code == 200:
        rel_id = old_rel.json()["id"]
        requests.delete(f"{api_host}/repos/{gh_repo}/releases/{rel_id}", headers=headers)
        requests.delete(f"{api_host}/repos/{gh_repo}/git/refs/tags/temp-reel", headers=headers)
        
        # Create a fresh release and upload the MP4 asset
        rel_res = requests.post(
        f"{api_host}/repos/{gh_repo}/releases",
        headers=headers,
        json={"tag_name": "temp-reel", "name": "Temp Reel", "draft": False}
    )
    rel_res.raise_for_status()
    upload_url = rel_res.json()["upload_url"].split("{")[0]
    
    with open(filepath, "rb") as f:
        asset_headers = headers.copy()
        asset_headers["Content-Type"] = "video/mp4"
        asset_res = requests.post(
            f"{upload_url}?name={filepath}",
            headers=asset_headers,
            data=f
        )
    asset_res.raise_for_status() 
    return asset_res.json()["browser_download_url"]
            
       # 6. Publish to Instagram Reels
def post_reel(video_url, song_title):
    graph_host = "https://graph.facebook.com"
    create_url = f"{graph_host}/v21.0/{IG_USER_ID}/media"
    caption = (
        f"Current mood: {song_title} 🎶🔥\n"
        f"Follow @viralwalavibe for daily trending beats & AI vibes! 🇮🇳✨\n\n"
        f"#ViralWalaVibe #TrendingReels #IndiaReels #AIVibes #ViralAudio"
    )
    payload = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
        "access_token": IG_ACCESS_TOKEN
    }

    container = requests.post(create_url, data=payload).json()
    creation_id = container.get("id")
    if not creation_id:
        raise Exception(f"Failed to create Reel container: {container}")

    for _ in range(15):
        time.sleep(5)
        status_url = f"{graph_host}/v21.0/{creation_id}"
        status_res = requests.get(
            status_url,
            params={"fields": "status_code", "access_token": IG_ACCESS_TOKEN}
        ).json()
        code = status_res.get("status_code")
        print("Instagram processing status:", code)
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise Exception(f"Instagram video processing error: {status_res}")

    publish_url = f"{graph_host}/v21.0/{IG_USER_ID}/media_publish"
    pub_res = requests.post(publish_url, data={
        "creation_id": creation_id,
        "access_token": IG_ACCESS_TOKEN
    }).json()
    print("Published Reel successfully:", pub_res)

if __name__ == "__main__":
    title = get_trending_track()
    print(f"Selected Track: {title}")

    char_img = generate_free_ai_character()
    create_animated_reel(char_img, title)

    public_url = get_public_video_url(VIDEO_FILE)
    print(f"Public Video URL: {public_url}")

    post_reel(public_url, title)

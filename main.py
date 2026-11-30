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

# 1. Try Meta Audio API; safely fall back to built-in viral beat
def get_trending_track():
    url = f"https://facebook.com{IG_USER_ID}/ig_audio"
    params = {"access_token": IG_ACCESS_TOKEN}
    try:
        res = requests.get(url, params=params, timeout=15)
        if res.status_code == 200 and res.text.strip():
            data = res.json().get("data", [])
            if data:
                chosen = random.choice(data[:10])
                return chosen["audio_id"], chosen.get("title", "Trending Beat")
    except Exception as e:
        print(f"Using built-in beat ({e})")

    fallback_vibes = [
        "Midnight Mumbai Lo-Fi",
        "Desi Bass Drop 2026",
        "Neon Rain Chill Beat",
        "Late Night Drive Vibes",
        "Cyber Phonk India"
    ]
    return None, random.choice(fallback_vibes)

# 2. Generate 9:16 AI Character Image for FREE (with safe URL handling + fallback)
def generate_free_ai_character(song_title):
    prompts = [
        "cute 3D Pixar style Indian boy wearing neon headphones vibing to music in Mumbai rain, cinematic lighting, vertical",
        "stylish 3D animated cool cat wearing sunglasses and gold chain dancing on a glowing stage, vibrant colors, vertical",
        "aesthetic anime girl sitting by a train window at sunset listening to music, lo-fi vibes, masterpiece, vertical",
        "futuristic cute mini robot DJ mixing music at a colorful neon party, 3D render, vibrant glow, vertical"
    ]
    chosen_prompt = random.choice(prompts)
    encoded = urllib.parse.quote(chosen_prompt, safe="")
    seed = random.randint(1, 999999)

    base_host = "https://image.pollinations.ai"
    image_url = f"{base_host}/prompt/{encoded}?width=1080&height=1920&seed={seed}&nologo=true"

    try:
        response = requests.get(image_url, timeout=60)
        response.raise_for_status()
        return Image.open(io.BytesIO(response.content)).convert("RGB")
    except Exception as e:
        print(f"Pollinations fallback triggered ({e}), generating neon character card...")
        img = Image.new("RGB", (WIDTH, HEIGHT), (12, 16, 36))
        draw = ImageDraw.Draw(img)
        for r in range(420, 60, -40):
            color = (0, 229, 255) if (r // 40) % 2 == 0 else (255, 0, 128)
            draw.ellipse((WIDTH//2 - r, HEIGHT//2 - r - 100, WIDTH//2 + r, HEIGHT//2 + r - 100), outline=color, width=8)
        return img

# 3. Generate a copyright-free electronic/lo-fi synth beat in Python
def build_synth_beat():
    def make_audio(t):
        t = np.asarray(t)
        beat_phase = (t * 2.0) % 1.0
        bass = 0.22 * np.exp(-beat_phase * 5.0) * np.sin(2 * np.pi * 65.41 * t)

        chord_phase = (t * 0.5) % 1.0
        pad = 0.10 * np.exp(-chord_phase * 1.5) * (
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
def create_animated_reel(base_img, song_title, use_custom_audio):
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
        draw.text((140, 1575), f"VIRAL WALA VIBE  |  {song_title[:26].upper()}", fill=(0, 240, 255))

        return np.array(frame)

    clip = VideoClip(make_frame, duration=DURATION)
    if use_custom_audio:
        clip = clip.set_audio(build_synth_beat())
        clip.write_videofile(VIDEO_FILE, fps=FPS, codec="libx264", audio_codec="aac")
    else:
        clip.write_videofile(VIDEO_FILE, fps=FPS, codec="libx264", audio=False)

# 5. Upload MP4 to temporary free file host so Instagram Graph API can read the URL
def get_public_video_url(filepath):
    with open(filepath, "rb") as f:
        res = requests.post("https://tmpfiles.org", files={"file": f}).json()
    raw_url = res["data"]["url"]
    return raw_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")

# 6. Publish to Instagram Reels (auto-shares to Viral Wala Vibe Facebook Page)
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
        "caption": caption,
        "share_to_feed": "true",
        "access_token": IG_ACCESS_TOKEN
    }
    if audio_id:
        payload["audio_id"] = audio_id

    container = requests.post(create_url, data=payload).json()
    creation_id = container.get("id")
    if not creation_id:
        raise Exception(f"Failed to create Reel container: {container}")

    for _ in range(12):
        time.sleep(5)
        status_res = requests.get(
            f"https://facebook.com{creation_id}",
            params={"fields": "status_code", "access_token": IG_ACCESS_TOKEN}
        ).json()
        code = status_res.get("status_code")
        print("Instagram processing status:", code)
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise Exception(f"Instagram video processing error: {status_res}")

    publish_url = f"https://facebook.com{IG_USER_ID}/media_publish"
    pub_res = requests.post(publish_url, data={
        "creation_id": creation_id,
        "access_token": IG_ACCESS_TOKEN
    }).json()
    print("Published Reel successfully:", pub_res)

if __name__ == "__main__":
    audio_id, title = get_trending_track()
    print(f"Selected Track: {title} (audio_id={audio_id})")

    char_img = generate_free_ai_character(title)
    create_animated_reel(char_img, title, use_custom_audio=(audio_id is None))

    public_url = get_public_video_url(VIDEO_FILE)
    print(f"Temporary Public Video URL: {public_url}")

    post_reel(public_url, audio_id, title)

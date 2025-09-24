import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

from django.conf import settings


def _try_run(cmd: list[str]) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, text=True)
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, '', f'Command not found: {cmd[0]}'


def build_prompt_from_lyrics(lyrics: str, title: str | None = None) -> str:
    """
    Try to use a local LLM (Qwen) to analyze lyrics and produce a short cinematic prompt
    for a vertical music video. Fall back to a heuristic if no local LLM is available.
    """
    base_instruction = (
        "Create a concise visual prompt (max 80 words) describing a dynamic, vertical (9:16) "
        "music video suitable for TikTok. Avoid text overlays. Emphasize mood, setting, lighting, "
        "color palette, camera movement, and pacing."
    )
    if not lyrics:
        lyrics = ""

    # Attempt 1: qwen-cli (fictional simple CLI)
    prompt = None
    qwen_input = (
        f"{base_instruction}\nSong Title: {title or ''}\nLyrics excerpt: {lyrics[:1000]}\n"
        "Return only the prompt, no extra commentary."
    )
    for exe in ("qwen-cli", "ollama"):
        if exe == "qwen-cli":
            rc, out, err = _try_run([exe, "prompt", qwen_input])
            if rc == 0 and out.strip():
                prompt = out.strip()
                break
        elif exe == "ollama":
            # Try an ollama qwen model if available
            rc, out, err = _try_run([exe, "run", "qwen2", qwen_input])
            if rc == 0 and out.strip():
                prompt = out.strip()
                break

    if not prompt:
        # Heuristic fallback
        mood = "melancholic" if any(w in lyrics.lower() for w in ["cry", "lonely", "rain", "sad"]) else "uplifting"
        setting = "neon-lit city night" if "night" in lyrics.lower() else "golden hour beach"
        movement = "handheld, smooth gimbal shots, quick cuts"
        color = "teal and orange" if mood == "uplifting" else "cool blue and purple"
        prompt = (
            f"Vertical 9:16 {mood} music video, {setting}, {movement}, cinematic lighting, {color} palette, "
            "shallow depth of field, atmospheric haze, lens flares, no on-screen text, dynamic pacing."
        )

    return prompt


essential_ffmpeg_args = [
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
]


def generate_vertical_video(prompt: str, audio_path: str | None, out_dir: Path) -> Path:
    """
    Try to use a local text-to-video tool (ltxv) to generate a vertical MP4 (1080x1920).
    If unavailable, generate a placeholder vertical video with a solid background and the prompt as burned-in scrolling text.
    If audio_path is provided, mux it into the final output; duration follows the audio if present.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    raw_video = out_dir / f"gen_{timestamp}.mp4"
    final_video = out_dir / f"final_{timestamp}.mp4"

    # Attempt 1: ltxv CLI
    rc, out, err = _try_run(["ltxv", "--width", "1080", "--height", "1920", "--prompt", prompt, "--output", str(raw_video)])
    if rc != 0 or not raw_video.exists():
        # Fallback: generate simple animated background with moving gradient and text
        # Duration: if audio is present, use its duration; else 15 seconds
        duration = "15"
        if audio_path and os.path.exists(audio_path):
            # Probe with ffprobe
            rc2, out2, err2 = _try_run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", audio_path])
            if rc2 == 0 and out2.strip():
                try:
                    duration = str(min(int(float(out2.strip())) + 1, 180))
                except Exception:
                    duration = "15"
        # Create background (moving color gradient) and overlay scrolling prompt text
        # Use a simple color background if gradient is complex for portability
        drawtext = (
            f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{prompt.replace(':', '\\:').replace('\n',' ')}':"
            "fontcolor=white:fontsize=48:x=(w/2-text_w/2):y=h-(t*60)"
        )
        _try_run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:d={duration}",
            "-vf", drawtext, "-r", "30", *essential_ffmpeg_args, str(raw_video)
        ])

    # If we have audio, mux it
    if audio_path and os.path.exists(audio_path):
        _try_run(["ffmpeg", "-y", "-i", str(raw_video), "-i", audio_path, "-c:v", "copy", "-c:a", "aac", "-shortest", str(final_video)])
        if final_video.exists():
            return final_video

    return raw_video if raw_video.exists() else final_video


def generate_video_for_lyrics(lyrics: str, song_title: str, audio_file_path: str | None) -> tuple[str, str]:
    """
    High-level API used by serializers/views. Returns (prompt, video_path).
    Output path is within MEDIA_ROOT/videos.
    """
    prompt = build_prompt_from_lyrics(lyrics, song_title)
    videos_dir = Path(settings.MEDIA_ROOT) / "videos"
    video_path = generate_vertical_video(prompt, audio_file_path, videos_dir)
    return prompt, str(video_path)

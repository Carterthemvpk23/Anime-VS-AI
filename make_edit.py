"""Beat-synced edit maker. Put your own clips in ./clips and your audio at ./audio.mp3.
Install: pip install moviepy librosa

Folders (created automatically):
  projects/in_progress/<name>/  -> edits being worked on
  projects/ready_to_post/<name>/ -> finished video + caption, ready to upload by hand
  projects/posted/<name>/       -> move finished ones here after you post them
"""
import glob
import os
import random
import re
import shutil
import librosa
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

CLIPS_DIR = "clips"
AUDIO_PATH = "audio.mp3"
MAX_SECONDS = 30
SIZE = (1080, 1920)  # vertical for TikTok
ROOT = "projects"
STAGES = ["in_progress", "ready_to_post", "posted"]

BROAD_TAGS = ["fyp", "foryou", "foryoupage", "viral", "edit", "trending"]
EXTRA_TAGS = ["movie", "cinema", "moviescenes", "edits", "scenes"]
HOOKS = [
    "Wait for the beat drop",
    "This edit hits different",
    "Nobody is ready for this one",
]


def setup_folders():
    for stage in STAGES:
        os.makedirs(os.path.join(ROOT, stage), exist_ok=True)


def safe_name(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "edit"


def make_caption(topic, extra_tags=6):
    topic_tag = topic.lower().replace(" ", "")
    tags = [topic_tag, topic_tag + "edit"] + random.sample(EXTRA_TAGS, 3)
    tags += random.sample(BROAD_TAGS, 3)
    unique = list(dict.fromkeys(tags))[: extra_tags + 2]
    return random.choice(HOOKS) + " " + " ".join("#" + t for t in unique)


def beat_times(path, limit):
    y, sr = librosa.load(path, duration=limit)
    _, beats = librosa.beat.beat_track(y=y, sr=sr)
    times = list(librosa.frames_to_time(beats, sr=sr))
    return [t for t in times if t < limit]


def fit_vertical(clip):
    clip = clip.resize(height=SIZE[1])
    return clip.crop(x_center=clip.w / 2, width=SIZE[0])


def main():
    setup_folders()
    topic = input("What is this edit about? (e.g. Bolt): ").strip() or "edit"
    name = safe_name(topic)
    work_dir = os.path.join(ROOT, "in_progress", name)
    os.makedirs(work_dir, exist_ok=True)

    files = glob.glob(f"{CLIPS_DIR}/*.mp4")
    if not files:
        raise SystemExit("Add some .mp4 clips to the clips folder first.")
    audio = AudioFileClip(AUDIO_PATH).subclip(0, MAX_SECONDS)
    beats = [0.0] + beat_times(AUDIO_PATH, MAX_SECONDS) + [audio.duration]
    pieces = []
    for start, end in zip(beats, beats[1:]):
        length = end - start
        if length < 0.2:
            continue
        src = VideoFileClip(random.choice(files))
        if src.duration <= length:
            pieces.append(fit_vertical(src.subclip(0, src.duration)))
            continue
        offset = random.uniform(0, src.duration - length)
        pieces.append(fit_vertical(src.subclip(offset, offset + length)))
    video = concatenate_videoclips(pieces).set_audio(audio)
    video.write_videofile(os.path.join(work_dir, "edit.mp4"), fps=30)

    caption = make_caption(topic)
    with open(os.path.join(work_dir, "caption.txt"), "w") as f:
        f.write(caption)

    ready_dir = os.path.join(ROOT, "ready_to_post", name)
    if os.path.exists(ready_dir):
        shutil.rmtree(ready_dir)
    shutil.move(work_dir, ready_dir)
    print("Done! Your edit is in", ready_dir)
    print("Caption:", caption)
    print("After you post it, move the folder into projects/posted.")


if __name__ == "__main__":
    main()

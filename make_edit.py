"""Beat-synced edit maker. Put your own clips in ./clips and your audio at ./audio.mp3.
Install: pip install moviepy librosa
"""
import glob
import random
import librosa
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

CLIPS_DIR = "clips"
AUDIO_PATH = "audio.mp3"
OUTPUT = "edit.mp4"
CAPTION_FILE = "edit_caption.txt"
MAX_SECONDS = 30
SIZE = (1080, 1920)  # vertical for TikTok

BROAD_TAGS = ["fyp", "foryou", "foryoupage", "viral", "edit", "trending"]
EXTRA_TAGS = ["movie", "cinema", "moviescenes", "edits", "scenes"]
HOOKS = [
    "Wait for the beat drop",
    "This edit hits different",
    "Nobody is ready for this one",
]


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
    topic = input("What is this edit about? (e.g. Bolt): ").strip() or "edit"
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
    video.write_videofile(OUTPUT, fps=30)
    caption = make_caption(topic)
    with open(CAPTION_FILE, "w") as f:
        f.write(caption)
    print("Caption:", caption)


if __name__ == "__main__":
    main()

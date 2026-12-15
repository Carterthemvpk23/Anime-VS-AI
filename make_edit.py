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
MAX_SECONDS = 30
SIZE = (1080, 1920)  # vertical for TikTok


def beat_times(path, limit):
    y, sr = librosa.load(path, duration=limit)
    _, beats = librosa.beat.beat_track(y=y, sr=sr)
    times = list(librosa.frames_to_time(beats, sr=sr))
    return [t for t in times if t < limit]


def fit_vertical(clip):
    clip = clip.resize(height=SIZE[1])
    return clip.crop(x_center=clip.w / 2, width=SIZE[0])


def main():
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


if __name__ == "__main__":
    main()

"""CreatorKit: local media exports for creators."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

MODES = {
    "compact": ("mp4", "-map 0:v:0 -map 0:a:0? -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart"),
    "mp3": ("mp3", "-map 0:a:0 -c:a libmp3lame -b:a 192k"),
    "wav": ("wav", "-map 0:a:0 -c:a pcm_s16le"),
    "webm": ("webm", "-map 0:v:0 -map 0:a:0? -c:v libvpx-vp9 -deadline realtime -cpu-used 5 -crf 34 -b:v 0 -c:a libopus"),
    "extract": ("srt", "-map 0:s:0 -c:s srt"),
    "captions": ("srt", ""),
}


def timestamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{ms//1000:02},{ms%1000:03}"


def transcribe(source, target):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError("For automatic captions install faster-whisper. See README.") from None
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    import numpy as np
    audio = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(source), "-map", "0:a:0",
         "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"],
        capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if audio.returncode:
        raise RuntimeError(audio.stderr.decode(errors="replace")[-600:])
    segments, _ = model.transcribe(np.frombuffer(audio.stdout, dtype="<f4"), beam_size=1)
    with target.open("w", encoding="utf-8") as stream:
        for i, segment in enumerate(segments, 1):
            stream.write(f"{i}\n{timestamp(segment.start)} --> {timestamp(segment.end)}\n"
                         f"{segment.text.strip()}\n\n")


def export(source, mode):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Choose a media file.")
    ext, flags = MODES[mode]
    dest = source.with_name(f"{source.stem}-{mode}.{ext}")
    if dest.exists():
        raise FileExistsError(f"Move or rename the previous export first: {dest}")
    with tempfile.TemporaryDirectory(dir=source.parent) as scratch:
        tmp = Path(scratch) / dest.name
        if mode == "captions":
            transcribe(source, tmp)
        else:
            args = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(source)]
            if mode == "compact":
                args += ["-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2"]
            result = subprocess.run(args + flags.split() + [str(tmp)], capture_output=True,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if result.returncode:
                raise RuntimeError(result.stderr.decode(errors="replace")[-600:])
        if not tmp.stat().st_size:
            raise RuntimeError("Empty output. Check the input track or speech.")
        if os.name == "nt":
            tmp.rename(dest)
        else:
            os.link(tmp, dest)
    return dest


def desktop():
    import tkinter as tk
    from tkinter import ttk, filedialog
    from concurrent.futures import ThreadPoolExecutor

    root = tk.Tk()
    root.title("CreatorKit")
    root.configure(bg="#142338")
    panel = tk.Frame(root, bg="#142338", padx=32, pady=28)
    panel.pack()
    pool = ThreadPoolExecutor(1)
    mode = tk.StringVar(value="compact")
    status = tk.StringVar(value="Exports appear beside your original file.")

    def label(text, size, color):
        tk.Label(panel, text=text, fg=color, bg="#142338",
                 font=("Segoe UI", size, "bold")).pack(anchor="w")

    def start():
        path = filedialog.askopenfilename(title="Choose source media")
        if not path:
            return
        button.config(state="disabled")
        menu.config(state="disabled")
        status.set("Processing " + Path(path).name)
        task = pool.submit(export, path, mode.get())

        def poll():
            if not task.done():
                root.after(200, poll)
                return
            button.config(state="normal")
            menu.config(state="readonly")
            try:
                status.set("Saved " + str(task.result()))
            except Exception as exc:
                status.set(str(exc))
        poll()

    label("CREATORKIT    /    0.1", 10, "#75e9ce")
    label("Export media", 24, "white")
    label("compact = MP4   /   extract = embedded subtitles", 10, "#bacbe2")
    label("captions = speech to SRT (optional model)", 10, "#bacbe2")
    menu = ttk.Combobox(panel, textvariable=mode, values=list(MODES), state="readonly")
    menu.pack(fill="x", pady=16)
    button = tk.Button(panel, text="Choose file and export", command=start, bg="#75e9ce",
                       fg="#142338", relief="flat", pady=10, font=("Segoe UI", 11, "bold"))
    button.pack(fill="x")
    tk.Label(panel, textvariable=status, bg="#142338", fg="white", wraplength=360,
             justify="left").pack(anchor="w", pady=12)
    root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=MODES)
    parser.add_argument("file", nargs="?")
    options = parser.parse_args()
    if not options.mode:
        desktop()
    elif not options.file:
        parser.error("Missing input file")
    else:
        try:
            print(export(options.file, options.mode))
        except Exception as error:
            parser.exit(1, str(error) + "\n")


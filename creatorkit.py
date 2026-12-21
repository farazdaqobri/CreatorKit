"""CreatorKit: local media exports for creators."""
import argparse
import shutil
import sys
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


STYLES = {
    "classic": "FontSize=22,Outline=2,Shadow=0",
    "gold": "FontSize=24,Bold=1,PrimaryColour=&H003ADFFF,Outline=2",
    "box": "FontSize=21,BorderStyle=3,Outline=4,OutlineColour=&H80000000",
}
MODES["style"] = MODES["compact"]


def export(source, mode, style="classic"):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Choose a media file.")
    ext, flags = MODES[mode]
    suffix = mode
    if mode == "style":
        if style not in STYLES:
            raise ValueError("Unknown subtitle style")
        suffix = style
    dest = source.with_name(f"{source.stem}-{suffix}.{ext}")
    if dest.exists():
        raise FileExistsError(f"Move or rename the previous export first: {dest}")
    with tempfile.TemporaryDirectory(dir=source.parent) as scratch:
        tmp = Path(scratch) / dest.name
        if mode == "captions":
            transcribe(source, tmp)
        else:
            args = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(source)]
            if mode == "style":
                sub = next((f for f in (source.with_suffix(".srt"),
                            source.with_name(source.stem + "-captions.srt"),
                            source.with_name(source.stem + "-extract.srt")) if f.is_file()), None)
                if not sub:
                    raise ValueError("Add a matching .srt file beside the video first.")
                shutil.copyfile(sub, Path(scratch) / "text.srt")
                args += ["-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2,"
                         f"subtitles=text.srt:force_style='{STYLES[style]}'"]
            elif mode == "compact":
                args += ["-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2"]
            result = subprocess.run(args + flags.split() + [str(tmp)], cwd=scratch, capture_output=True,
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
    from tkinter import filedialog, ttk
    from concurrent.futures import ThreadPoolExecutor

    root = tk.Tk()
    root.title("CreatorKit 0.2")
    bg, ink, mint, dim = "#10171f", "#f2f6fc", "#80f4c4", "#a1b3c6"
    root.configure(bg=bg)
    root.resizable(False, False)
    panel = tk.Frame(root, bg=bg, padx=30, pady=24)
    panel.pack()
    labels = {"Compress to MP4": "compact", "WebM video": "webm",
              "MP3 audio": "mp3", "WAV audio": "wav",
              "Extract subtitles": "extract", "Burn in subtitles": "style"}
    if not getattr(sys, "frozen", False):
        labels["Generate captions"] = "captions"
    paths = []
    pool = ThreadPoolExecutor(1)

    def label(text, size, color=ink):
        item = tk.Label(panel, text=text, font=("Segoe UI", size, "bold"),
                        bg=bg, fg=color, anchor="w")
        item.pack(fill="x")
        return item

    label("CREATORKIT     /     0.2", 10, mint)
    label("Export media", 24)
    label("01    FORMAT                                         02    SUBTITLE STYLE", 9, dim).pack_configure(pady=(20, 6))
    row = tk.Frame(panel, bg=bg)
    row.pack(fill="x")
    def picker(values, width):
        box = ttk.Combobox(row, values=list(values), state="readonly",
                           width=width, font=("Segoe UI", 11))
        box.current(0)
        box.pack(side="left", padx=(0, 12))
        return box
    fmt = picker(labels, 26)
    style = picker(STYLES, 16)
    note = label("", 9, dim)
    note.pack_configure(pady=10)

    def refresh(event=None):
        kind = labels[fmt.get()]
        style.config(state="readonly" if kind == "style" else "disabled")
        note.config(text={"style": "Pair each video with its SRT file in the same folder.",
                          "captions": "Requires faster-whisper. First use downloads the model."
                          }.get(kind, "Saved beside each original. Existing files stay untouched."))
    fmt.bind("<<ComboboxSelected>>", refresh)
    refresh()
    queue = tk.Listbox(panel, width=58, height=6, bg="#1c2937", fg=ink,
                       font=("Consolas", 10), bd=0, highlightthickness=0,
                       selectbackground="#34485c", selectforeground=ink)
    queue.pack(fill="x", ipady=8)
    bar = ttk.Progressbar(panel)
    bar.pack(fill="x", pady=(14, 6))
    status = label("Choose one or more media files.", 10)
    errors = tk.StringVar()
    tk.Label(panel, textvariable=errors, wraplength=445, justify="left", bg=bg,
             fg="#ffbd94").pack(anchor="w")

    def choose():
        selection = filedialog.askopenfilenames(title="Choose media")
        if selection:
            paths[:] = selection
            queue.delete(0, "end")
            for path in paths:
                queue.insert("end", "  Ready    " + Path(path).name)
            bar.config(value=0, maximum=len(paths))
            errors.set("")
            status.config(text=f"{len(paths)} selected")
            run.config(state="normal")

    def start():
        kind, preset = labels[fmt.get()], style.get()
        for widget in (fmt, style, add, run):
            widget.config(state="disabled")
        failures = []

        def process(i):
            if i == len(paths):
                status.config(text=f"{i-len(failures)} exported   /   {len(failures)} failed")
                errors.set(failures[0][:220] if failures else "")
                add.config(state="normal")
                fmt.config(state="readonly")
                refresh()
                return
            queue.see(i)
            status.config(text=f"Exporting {i+1} of {len(paths)}")
            task = pool.submit(export, paths[i], kind, preset)

            def poll():
                if not task.done():
                    root.after(100, poll)
                    return
                try:
                    line = "  Saved    " + task.result().name
                except Exception as exc:
                    line = "  Failed   " + Path(paths[i]).name
                    failures.append(str(exc))
                queue.delete(i)
                queue.insert(i, line)
                queue.itemconfig(i, fg="#ffbd94" if line.startswith("  Failed") else mint)
                bar.config(value=i+1)
                process(i+1)
            root.after(100, poll)
        process(0)

    def button(text, action, color):
        btn = tk.Button(panel, text=text, command=action, bg=color, fg=bg,
                        font=("Segoe UI", 11, "bold"), relief="flat", pady=8, width=21)
        btn.pack(side="left", expand=True, fill="x", padx=3)
        return btn
    add = button("Choose files", choose, ink)
    run = button("Export queue", start, mint)
    run.config(state="disabled")
    if not shutil.which("ffmpeg"):
        errors.set("Install FFmpeg and add it to PATH, then reopen CreatorKit.")
        add.config(state="disabled")
    root.mainloop()


if __name__ == "__main__":
    if getattr(sys, "frozen", False):
        desktop()
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("mode", nargs="?", choices=MODES)
        parser.add_argument("files", nargs="*")
        parser.add_argument("--style", choices=STYLES, default="classic")
        options = parser.parse_intermixed_args()
        if not options.mode:
            desktop()
        elif not options.files:
            parser.error("Missing input file")
        else:
            failed = False
            for path in options.files:
                try:
                    print(export(path, options.mode, options.style))
                except Exception as error:
                    print(path, error, file=sys.stderr)
                    failed = True
            sys.exit(int(failed))

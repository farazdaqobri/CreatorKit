# CreatorKit

[Website and video demo](https://farazdaqobri.github.io/CreatorKit/) · [Windows release](https://github.com/farazdaqobri/CreatorKit/releases/latest) · [Feedback](https://github.com/farazdaqobri/CreatorKit/issues/new/choose)

Batch video compression, audio conversion and styled subtitle exports on your computer.
No account required. Choose files, then select **Export queue**. Jobs run one at a time.
Check the results before closing the window. Existing exports are never replaced.

**First time here?** [Try two sample clips](examples/README.md) and [report what worked or got in the way](https://github.com/farazdaqobri/CreatorKit/issues/new?template=trial.yml). No personal footage needed.

**Want to contribute?** Browse [beginner-friendly issues](https://github.com/farazdaqobri/CreatorKit/labels/good%20first%20issue) and read the [test guide](CONTRIBUTING.md).

| Queue | Completed |
|---|---|
| ![Three videos queued](docs/queue.png) | ![Three successful exports](docs/complete.png) |

## Install

Install a full [FFmpeg](https://ffmpeg.org/download.html) build with libass, x264,
VP9 and ffprobe on PATH. Verify with `ffmpeg -version`.

- Windows x64: download CreatorKit.exe from Releases. It is unsigned. Verify its SHA-256
  against the release checksum. This build excludes automatic speech recognition.
- Python 3.10+ with Tk: run `python creatorkit.py` or open Launch-CreatorKit.pyw.
  For speech recognition run `python -m pip install faster-whisper`.
  The first transcription downloads Whisper tiny. Audio is decoded in memory.
  Start with short clips and review generated captions before delivery.

## Examples

    python creatorkit.py compact "first clip.mov" second.mp4
    python creatorkit.py captions interview.mp4
    python creatorkit.py style interview.mp4 --style gold
    python creatorkit.py --help

| Mode | Output |
|---|---|
| compact | H.264 MP4 with AAC if present. Size may increase on already compressed files. |
| webm | VP9 video with optional Opus |
| mp3 / wav | 192 kbps MP3 or 16-bit PCM WAV |
| extract | First embedded text subtitle track to SRT |
| captions | Speech to SRT, Python version only |
| style | MP4 with permanent classic, gold or box captions |

For clip.mp4, style uses the first existing file in this order:
clip.srt, clip-captions.srt, clip-extract.srt. Use UTF-8 text.
Results such as clip-gold.mp4 appear next to the original. Two files with the
same stem can conflict. Rename one first. A failed job does not stop later jobs.
The command line returns a nonzero exit code if any job fails.

## Troubleshooting caption exports on Windows

If a caption export fails, check the FFmpeg on PATH in PowerShell:

    ffmpeg -hide_banner -filters | Select-String '^\s*\S+\s+subtitles\s'

A line containing `subtitles` in the filter name means the filter is available. This check does not guarantee every export will succeed.

If PowerShell cannot find `ffmpeg`, install a full build from the [FFmpeg download page](https://ffmpeg.org/download.html), add its `bin` directory to PATH, and open a new PowerShell window. If the command runs but shows no line, use a build with libass enabled and retry. Restart CreatorKit after changing PATH so it can see the updated environment.

## Development

See [Contributing](CONTRIBUTING.md) for tests and build instructions.
MIT for CreatorKit. FFmpeg, Python runtime components and model dependencies
retain their respective licenses.

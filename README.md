# CreatorKit

A small desktop tool and command line for local video, audio and subtitle exports.
No account or cloud media upload required.

## Quick start

Install Python 3.10+ with Tk and a full FFmpeg build with ffprobe on PATH.
On Windows, double-click **Launch-CreatorKit.pyw** or run:

    python creatorkit.py

Choose an export type, then choose a file. The output appears beside the
original. For example, compact turns "demo.mov" into "demo-compact.mp4".
Rename an existing export before repeating a job. Keep the window open
until the saved path appears.

| Mode | Output |
| --- | --- |
| compact | H.264 MP4 with AAC audio when available. File size varies. |
| webm | VP9 video with optional Opus audio |
| mp3 | 192 kbps audio |
| wav | 16-bit PCM audio |
| extract | First embedded text subtitle track as SRT |
| captions | Generate SRT from speech using multilingual Whisper tiny |

## Automatic captions

Install the optional package in the same Python environment:

    python -m pip install faster-whisper
    python creatorkit.py captions "interview.mp4"

The first run needs internet to download model weights from Hugging Face.
Speech recognition runs locally on CPU. Review names and timing before delivery.
Image subtitles need OCR and cannot be converted by extract.

## Command line

    python creatorkit.py compact "client preview.mov"
    python creatorkit.py mp3 "interview.mp4"
    python creatorkit.py --help

## Contributing

Run python -m unittest -v from the project folder. Tests generate a synthetic
clip with FFmpeg and check codecs, subtitle extraction and file protection.
When reporting bugs include the export mode, OS, FFmpeg version and sanitized
error. Keep client footage and private file paths out of issues.

## License

MIT for CreatorKit. FFmpeg and optional model dependencies are installed separately
and remain under their own licenses.


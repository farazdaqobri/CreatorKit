# Contributing

Try a synthetic video before testing client footage. Report reproducible problems
through Issues. Include OS, FFmpeg version, mode and expected result. Redact paths.
Do not post confidential recordings, account details or private logs.

Run `python -m unittest -v` from the repository root with FFmpeg and ffprobe on PATH.
Tests use temporary synthetic media. Include a regression test for a bug fix.
Keep pull requests focused on one change and describe how you verified it.

To build the desktop executable on Windows, start in a fresh Python 3.12 virtual
environment without faster-whisper. Install PyInstaller 6.22.3 and run:

    python -m PyInstaller --onefile --windowed --name CreatorKit creatorkit.py

The output is dist/CreatorKit.exe. Test it with FFmpeg on PATH.

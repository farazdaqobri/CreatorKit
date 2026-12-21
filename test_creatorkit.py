import subprocess
import tempfile
import unittest
from pathlib import Path
from creatorkit import export, timestamp


class Exports(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.clip = Path(folder.name) / "sample video.mkv"
        subs = self.clip.with_suffix(".srt")
        subs.write_text("1\n00:00:00,000 --> 00:00:00,800\nCreatorKit\n\n")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=160x120:duration=1", "-f", "lavfi", "-i",
                        "sine=duration=1", "-i", str(subs), "-c:s", "srt", str(self.clip)],
                       check=True)

    def test_formats(self):
        for mode, codec in [("compact", "h264"), ("webm", "vp9"),
                            ("mp3", "mp3"), ("wav", "pcm_s16le")]:
            with self.subTest(mode=mode):
                result = export(self.clip, mode)
                info = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                                "stream=codec_name", str(result)], text=True)
                self.assertIn("codec_name=" + codec, info)

    def test_subtitles(self):
        self.assertIn("CreatorKit", export(self.clip, "extract").read_text())
        self.assertEqual(timestamp(3599.9999), "01:00:00,000")

    def test_no_overwrite(self):
        dest = export(self.clip, "mp3")
        before = dest.read_bytes()
        with self.assertRaises(FileExistsError):
            export(self.clip, "mp3")
        self.assertEqual(before, dest.read_bytes())

    def test_missing_track(self):
        audio = export(self.clip, "wav")
        with self.assertRaises(RuntimeError):
            export(audio, "extract")
        self.assertFalse(list(audio.parent.glob("*-extract.srt")))

    def test_styles(self):
        frames = set()
        for style in ("classic", "gold", "box"):
            video = export(self.clip, "style", style)
            frames.add(subprocess.check_output(["ffmpeg", "-v", "error", "-i",
                       str(video), "-frames:v", "1", "-f", "md5", "-"]))
        self.assertEqual(len(frames), 3)

    def test_style_option_between_input_files(self):
        import sys
        second = self.clip.with_name("second clip.mkv")
        second.write_bytes(self.clip.read_bytes())
        second.with_suffix(".srt").write_bytes(self.clip.with_suffix(".srt").read_bytes())
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("creatorkit.py")),
                                 "style", str(self.clip), "--style", "gold", str(second)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for clip in (self.clip, second):
            self.assertGreater(clip.with_name(clip.stem + "-gold.mp4").stat().st_size, 0)

    def test_batch_continues(self):
        import sys
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("creatorkit.py")),
                                 "compact", str(self.clip.with_suffix(".missing")), str(self.clip)])
        self.assertEqual(result.returncode, 1)
        self.assertTrue(self.clip.with_name("sample video-compact.mp4").is_file())

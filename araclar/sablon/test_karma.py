#!/usr/bin/env python3
"""Standart kütüphane + ffmpeg ile karma blok ve kesit regresyonları."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import karma


class KarmaTest(unittest.TestCase):
    def test_legacy(self):
        self.assertFalse(karma.dogrula({"blocks": [{"image": "1.jpg"}]}, "."))

    def test_validation(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "test.mp4").touch()
            good = {"video": "test.mp4", "label": "Actual footage", "video_start": 1, "video_end": 4}
            self.assertTrue(karma.dogrula({"blocks": [{"image": "1.jpg", "label": True}, good]}, d))
            for invalid in [dict(good, label=False), dict(good, video_start=-1), dict(good, video_end=0),
                            dict(good, video_fit="stretch"), dict(good, image="1.jpg"), dict(good, video="missing.mp4")]:
                with self.assertRaises(ValueError):
                    karma.dogrula({"blocks": [invalid]}, d)
            with self.assertRaises(ValueError):
                karma.dogrula({"blocks": [{"image": "1.jpg"}, good]}, d)

    def test_silent_exact_clip(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = str(Path(d)/"source.mp4"), str(Path(d)/"clip.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=24:duration=2",
                            "-f", "lavfi", "-i", "sine=frequency=800:duration=2", "-c:v", "libx264", "-c:a", "aac", "-shortest", src], check=True)
            r = karma.video_kes(src, dst, 18, 30, 0.5, 1.5, width=180, height=320)
            self.assertEqual(r["kare"], 18)
            streams = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", dst]))["streams"]
            self.assertEqual([s["codec_type"] for s in streams], ["video"])
            self.assertEqual(int(streams[0]["nb_frames"]), 18)
            short = str(Path(d)/"short.mp4")
            with self.assertRaises(ValueError):
                karma.video_kes(src, short, 30, 30, 0, 0.2, width=180, height=320)
            self.assertFalse(Path(short).exists())
            with self.assertRaises(ValueError):
                karma.video_kes(src, short, 30, 30, 1.9, width=180, height=320)
            self.assertFalse(Path(short).exists())


if __name__ == '__main__':
    unittest.main()

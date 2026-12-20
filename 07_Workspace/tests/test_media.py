"""Real in-memory media fixtures. No codecs or external tools are needed."""
import base64
import io
import struct
import unittest
import wave

from bridge.media import LIMIT, SKILLS, _duration


# Four solid-color frames captured with Chromium 145 MediaRecorder from
# a 96 by 54 canvas at 10 Hz. Keep the browser out of the unit test runtime.
VIDEO = base64.b64decode(
    "AAAAJGZ0eXBpc29tAAACAGlzb21pc282aXNvMnZwMDltcDQxAAACt21vb3YAAAB4bXZoZAEAAAAAAAAA50zq1AAA"
    "AADnTOrUAAAD6AAAAAAAAAGCAAEAAAEAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAA"
    "QAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAIPdHJhawAAAGh0a2hkAQAAAwAAAADnTOrUAAAAAOdM"
    "6tQAAAABAAAAAAAAAAAAAAGCAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAA"
    "QAAAAABgAAAANgAAAAABn21kaWEAAAAsbWRoZAEAAAAAAAAA50zq1AAAAADnTOrUAAB1MAAAAAAAAAGCVcQAAAAA"
    "AC1oZGxyAAAAAAAAAAB2aWRlAAAAAAAAAAAAAAAAVmlkZW9IYW5kbGVyAAAAAT5taW5mAAAAFHZtaGQAAAABAAAA"
    "AAAAAAAAAAAlZGluZgAAAB1kcmVmAAAAAAAAAAEAAAANdXJsIAAAAAEAAAAA/XN0YmwAAAAQc3RzYwAAAAAAAAAA"
    "AAAAEHN0dHMAAAAAAAAAAAAAABRzdHN6AAAAAAAAAAAAAAAAAAAAEHN0Y28AAAAAAAAAAAAAALFzdHNkAAAAAAAA"
    "AAEAAAChdnAwOQAAAAAAAAABAAAAAQAAAAAAAAAAAAAAAABgADYASAAAAEgAAAAAAAAAAQpWUEMgQ29kaW5nAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAABj//wAAABBwYXNwAAAAAQAAAAEAAAAUYnRydAAAAAAAAAAAAAAAAAAAABR2cGND"
    "AQAAAAAAgAYGBgAAAAAAE2NvbHJuY2x4AAYABgAGAAAAAChtdmV4AAAAIHRyZXgAAAAAAAAAAQAAAAEAAAAAAAAA"
    "AAAAAAAAAACAbW9vZgAAABBtZmhkAAAAAAAAAAEAAABodHJhZgAAABR0ZmhkAAIAIAAAAAEBAQAAAAAAFHRmZHQB"
    "AAAAAAAAAAAAAAAAAAA4dHJ1bgEAAwUAAAAEAAAAiAIAAAAAAA43AAAAZAAADTEAAAAtAAAOBwAAACgAAAPnAAAA"
    "KwAAAOxtZGF0gkmDQmAF8ANWBjgkHBg6AAAgQABrQ///Z5HeaO+toz1C4sI+X2OjBaqzVZr1lqgHE//8Z8BmXcVX"
    "OZQKjc2uG/kfgcwCYBUeU2xP4Bf////5saf////9tDTtNEBZj+NlIpmMAIYAQJLwoSCAAAxwAABzD1v9soAAP///"
    "/6Yg/////lGSHHhvrkH4WDup8eO4AIYAQJLwoSYAAAxwAABzDvkAAv///8mn///suIceG+uQfhYO6nx47gCGAECS"
    "8KEhgAAMcAAAcw9b/dsAAD///+yA///9fBDjw31yD8LB3U+PHcAAAAAATG1mcmEAAAA0dGZyYQEAAAAAAAABAAAA"
    "PwAAAAEAAAAAAAAAAAAAAAAAAALbAAAAAQAAAAEAAAABAAAAEG1mcm8AAAAAAAAATA=="
)


def inspect(name, raw):
    skill = next(skill for skill in SKILLS if skill.name == name)
    args = skill.inputs(content=base64.b64encode(raw).decode())
    return skill.run(args).data


class MediaTests(unittest.TestCase):
    def test_pcm_counts_and_rejects_truncation(self):
        output = io.BytesIO()
        with wave.open(output, "wb") as audio:
            audio.setparams((2, 2, 16000, 0, "NONE", ""))
            audio.writeframes(struct.pack("<hh", 721, -108) * 4000)
        result = inspect("media.wav", output.getvalue())
        self.assertEqual(result["sample_rate_hz"], 16000)
        self.assertEqual(result["duration_seconds"], 0.25)
        self.assertEqual(result["channels"], 2)
        self.assertEqual(result["sample_frames"], 4000)
        with self.assertRaises(ValueError):
            inspect("media.wav", output.getvalue()[:-2])

    def test_real_mp4_track(self):
        result = inspect("media.mp4", VIDEO)
        self.assertTrue(result["fragmented"])
        self.assertGreater(result["movie_seconds"], 0)
        track, = result["rows"]
        self.assertEqual(track["type"], "video")
        self.assertEqual(track["sample_entry"], "vp09")
        self.assertEqual((track["width"], track["height"]), (96, 54))

    def test_timing_versions_and_unknown_duration(self):
        self.assertEqual(_duration(bytes(12) + struct.pack(">II", 800, 1200)), 1.5)
        self.assertEqual(_duration(b"\x01" + bytes(19) + struct.pack(">IQ", 800, 200)), 0.25)
        self.assertIsNone(_duration(bytes(12) + struct.pack(">II", 800, 0xFFFFFFFF)))
        with self.assertRaises(ValueError):
            _duration(bytes(20))

    def test_invalid_boxes_and_nonvideo(self):
        for raw in (b"x", VIDEO[:25], VIDEO[:-10], VIDEO.replace(b"vide", b"soun"),
                    b"\0\0\0\x01ftyp" + bytes(8) + VIDEO, b"\0\0\0\x04test" + VIDEO):
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                inspect("media.mp4", raw)

    def test_bounded_base64(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                with self.assertRaises(ValueError):
                    skill.run(skill.inputs(content="not base64"))
                with self.assertRaisesRegex(ValueError, "2 MiB"):
                    inspect(skill.name, bytes(LIMIT + 1))

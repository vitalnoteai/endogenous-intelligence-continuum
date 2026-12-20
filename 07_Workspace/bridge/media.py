"""Bounded, in-memory inspection of user-supplied WAV and MP4 files."""
import base64
import io
import struct
import wave

from pydantic import Field

from .contracts import Inputs, Result, Skill


LIMIT = 2 * 1024 * 1024


def _file(extension):
    return Field(
        description=f"Base64-encoded {extension} file, up to 2 MiB decoded",
        min_length=1, max_length=4 * ((LIMIT + 2) // 3),
        json_schema_extra={"accept": extension, "encoding": "base64"},
    )


class Wav(Inputs):
    content: str = _file(".wav")


class Mp4(Inputs):
    content: str = _file(".mp4")


def _decode(content):
    try:
        raw = base64.b64decode(content, validate=True)
    except ValueError:
        raise ValueError("Supply a base64-encoded file") from None
    if len(raw) > LIMIT:
        raise ValueError("Choose a file no larger than 2 MiB")
    return raw


def wav(args: Wav) -> Result:
    raw = _decode(args.content)
    try:
        with wave.open(io.BytesIO(raw), "rb") as audio:
            channels, width, rate, count, _, _ = audio.getparams()
            if not count or not rate or count * channels * width > len(raw):
                raise ValueError("Missing or incomplete WAV frames")
            if len(audio.readframes(count)) != count * channels * width:
                raise ValueError("Incomplete WAV frames")
    except (EOFError, wave.Error, struct.error, RuntimeError):
        raise ValueError("Choose a complete, uncompressed PCM WAV file") from None
    return Result(
        summary=f"{count / rate:.4g} s of PCM audio at {rate} Hz, {channels} {'channel' if channels == 1 else 'channels'}.",
        data={"format": "PCM WAV", "file_bytes": len(raw), "channels": channels,
              "sample_rate_hz": rate, "bytes_per_sample": width,
              "sample_frames": count, "duration_seconds": count / rate},
        sources=["Submitted WAV"],
        limitations=["Duration is based on complete PCM frames. Speech and content are not interpreted."],
    )


def _uint(data, offset, length=4):
    if offset + length > len(data):
        raise ValueError("Truncated MP4 field")
    return int.from_bytes(data[offset:offset + length], "big")


def _boxes(data):
    """Read one container level. Child offsets never leave the enclosing payload."""
    boxes = {}
    offset = 0
    for _ in range(512):
        if offset == len(data):
            return boxes
        size = _uint(data, offset)
        kind = bytes(data[offset + 4:offset + 8])
        header = 16 if size == 1 else 8
        if size == 1:
            size = _uint(data, offset + 8, 8)
        if size == 0:
            size = len(data) - offset
        if not header <= size <= len(data) - offset:
            raise ValueError("Invalid MP4 box length")
        boxes.setdefault(kind, []).append(data[offset + header:offset + size])
        offset += size
    raise ValueError("Too many MP4 boxes in a single container")


def _one(boxes, kind):
    items = boxes.get(kind, [])
    if len(items) != 1:
        raise ValueError(f"Expected one {kind.decode()} box")
    return items[0]


def _duration(header):
    # Both mvhd and mdhd use 32-bit timestamps in version 0 and 64-bit in version 1.
    version = _uint(header, 0, 1)
    if version > 1:
        raise ValueError("Unsupported MP4 timing version")
    offset, length = (12, 4) if version == 0 else (20, 8)
    scale = _uint(header, offset)
    duration = _uint(header, offset + 4, length)
    if scale == 0:
        raise ValueError("Invalid MP4 timescale")
    return None if duration in (0, (1 << (8 * length)) - 1) else duration / scale


def _fourcc(data):
    if len(data) != 4 or not all(32 <= char < 127 for char in data):
        raise ValueError("Invalid MP4 identifier")
    return bytes(data).decode("ascii")


def _stream(track):
    media = _boxes(_one(_boxes(track), b"mdia"))
    kind = _fourcc(_one(media, b"hdlr")[8:12])
    duration = _duration(_one(media, b"mdhd"))
    table = _boxes(_one(_boxes(_one(media, b"minf")), b"stbl"))
    description = _one(table, b"stsd")
    if _uint(description, 4) != 1:
        raise ValueError("Only one sample description per track is supported")
    entries = _boxes(description[8:])
    if len(entries) != 1:
        raise ValueError("Invalid MP4 sample description")
    codec = next(iter(entries))
    entry = _one(entries, codec)
    result = {"type": {"vide": "video", "soun": "audio"}.get(kind, kind),
              "sample_entry": _fourcc(codec), "media_seconds": duration}
    if kind == "vide":
        width, height = _uint(entry, 24, 2), _uint(entry, 26, 2)
        if not width or not height:
            raise ValueError("Missing video dimensions")
        result.update(width=width, height=height)
    return result


def mp4(args: Mp4) -> Result:
    raw = _decode(args.content)
    boxes = _boxes(memoryview(raw))
    brand = _one(boxes, b"ftyp")
    if not 8 <= len(brand) <= 1024 or len(brand) % 4:
        raise ValueError("Invalid MP4 brands")
    brands = {_fourcc(brand[i:i + 4]) for i in range(0, len(brand), 4) if i != 4}
    if not brands.intersection({"isom", "iso2", "iso4", "iso5", "iso6", "mp41", "mp42", "avc1", "M4V "}):
        raise ValueError("Unsupported MP4 file type")
    if not any(boxes.get(b"mdat", [])):
        raise ValueError("Missing MP4 media payload")
    movie = _boxes(_one(boxes, b"moov"))
    duration = _duration(_one(movie, b"mvhd"))
    tracks = movie.get(b"trak", [])
    if len(tracks) > 32:
        raise ValueError("Choose a file with up to 32 tracks")
    streams = [_stream(track) for track in tracks]
    if not any(row["type"] == "video" for row in streams):
        raise ValueError("Expected a video track")
    timing = f"{duration:.4g} s" if duration else "movie duration unspecified"
    return Result(
        summary=f"MP4 with {len(streams)} {'track' if len(streams) == 1 else 'tracks'}, {timing}.",
        data={"format": "MP4", "major_brand": _fourcc(brand[:4]), "file_bytes": len(raw),
              "movie_seconds": duration, "fragmented": b"moof" in boxes, "rows": streams},
        sources=["Submitted MP4 headers"],
        limitations=["Header metadata only. Playback and media payloads have not been verified.",
                     "Dimensions precede display rotation. Empty or unknown durations appear as null."],
    )


SKILLS = [
    Skill("media.wav", "Inspect WAV", "Read PCM channels, timing and frame counts.",
          ["Audio", "Analyze"], Wav, wav),
    Skill("media.mp4", "Inspect MP4", "Read video dimensions, track formats and declared durations.",
          ["Video", "Analyze"], Mp4, mp4),
]

from pathlib import Path

from mutagen import File


def read_metadata(file_path):
    """Read audio metadata and return a dictionary."""

    path = Path(file_path)
    audio = File(str(path), easy=True)

    metadata = {
        "file_path": str(path.resolve()),
        "artist": "Unknown Artist",
        "title": path.stem,
        "album": "Unknown Album",
        "year": "",
        "format": path.suffix[1:].upper(),
        "bitrate": 0,
        "sample_rate": 0,
        "channels": "UNKNOWN",
    }

    if audio is None:
        return metadata

    metadata["artist"] = audio.get("artist", ["Unknown Artist"])[0]

    metadata["title"] = audio.get("title", [path.stem])[0]

    metadata["album"] = audio.get("album", ["Unknown Album"])[0]

    metadata["year"] = audio.get("date", [""])[0]

    # Read technical audio information
    if audio.info:
        metadata["bitrate"] = getattr(audio.info, "bitrate", 0)
        metadata["sample_rate"] = getattr(audio.info, "sample_rate", 0)

        channels = getattr(audio.info, "channels", 0)

        if channels == 1:
            metadata["channels"] = "MONO"
        elif channels == 2:
            metadata["channels"] = "STEREO"
        elif channels > 2:
            metadata["channels"] = f"{channels} CH"

    return metadata

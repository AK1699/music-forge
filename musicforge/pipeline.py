"""Music Forge pipeline: image-package + package -> one score + music-package.json.

The score is sized to the full story runtime (sum of scene durations, which the
image package already reports as the authoritative per-scene timing). The mood
brief is derived deterministically from the published Story Forge package.
"""

import datetime
import json
from pathlib import Path

from .brief import derive_brief
from .providers import get_provider

IMAGE_PACKAGE_RELPATH = Path("reports") / "image-package.json"
STORY_PACKAGE_RELPATH = Path("reports") / "package.json"
MUSIC_PACKAGE_RELPATH = Path("reports") / "music-package.json"
MUSIC_RELPATH = Path("audio") / "music.wav"


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def _load(project_dir, rel, what):
    path = Path(project_dir) / rel
    if not path.exists():
        raise FileNotFoundError(f"{rel} not found — {what}")
    with open(path) as f:
        return json.load(f)


def run(project_dir, provider_name="mock"):
    project_dir = Path(project_dir)
    img = _load(project_dir, IMAGE_PACKAGE_RELPATH, "run image-forge first")
    story = _load(project_dir, STORY_PACKAGE_RELPATH, "run story-forge package first")

    total = sum(s["duration_seconds"] for s in img["images"])
    brief = derive_brief(story)

    provider = get_provider(provider_name)
    provider.preflight()
    out = project_dir / MUSIC_RELPATH
    actual = provider.compose(brief["prompt"], total, out)
    ok = out.exists() and out.stat().st_size > 44

    package = {
        "project_id": img["project_id"],
        "story_id": img["story_id"],
        "title": img["title"],
        "generated": _now(),
        "provider": provider.name,
        "model": provider.model,
        "status": "pass" if ok else "fail",
        "file": str(MUSIC_RELPATH),
        "duration_seconds": round(actual, 3),
        "sample_rate": provider.sample_rate,
        "mood": brief["mood"],
        "genre": brief["genre"],
        "prompt": brief["prompt"],
        "next_modules": ["video-forge"],
    }
    out_path = project_dir / MUSIC_PACKAGE_RELPATH
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(package, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return package

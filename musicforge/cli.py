"""Music Forge CLI.

Usage:
  python3 -m musicforge run <project_dir> [--provider mock|acestep]
  python3 -m musicforge brief <project_dir>     # print the derived mood brief
"""

import argparse
import json
import sys

from . import pipeline
from .brief import derive_brief
from .providers import CapabilityGap


def cmd_run(args):
    try:
        pkg = pipeline.run(args.project_dir, args.provider)
    except CapabilityGap as e:
        print(f"✗ provider '{args.provider}' unavailable: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"✗ {e}", file=sys.stderr)
        sys.exit(1)
    print(f"✓ composed {pkg['duration_seconds']}s score "
          f"({pkg['provider']}/{pkg['model']}, {pkg['sample_rate']} Hz) — "
          f"{pkg['mood']} / {pkg['genre']} [{pkg['status']}]")
    print(f"✓ music package: {pipeline.MUSIC_PACKAGE_RELPATH}")


def cmd_brief(args):
    try:
        story = pipeline._load(args.project_dir, pipeline.STORY_PACKAGE_RELPATH,
                               "run story-forge package first")
    except FileNotFoundError as e:
        print(f"✗ {e}")
        sys.exit(1)
    print(json.dumps(derive_brief(story), indent=2, ensure_ascii=False))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="musicforge")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("run")
    p.add_argument("project_dir")
    p.add_argument("--provider", default="mock")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("brief")
    p.add_argument("project_dir")
    p.set_defaults(func=cmd_brief)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

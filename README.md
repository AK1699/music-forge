# music-forge

Score synthesis for the Creative Minds pipeline.

**Input:** `reports/image-package.json` (total runtime) + `reports/package.json` (visual bible → mood brief)
**Output:** `audio/music.wav` + `reports/music-package.json`

```bash
python3 -m musicforge run <project_dir> [--provider mock|acestep]
python3 -m musicforge brief <project_dir>     # inspect the derived mood brief
```

The mood brief is derived **deterministically** from the published Story Forge
package (style keywords, palette, rendering) — Music Forge never reads Story
Forge internal state. Same package → same brief.

## Providers

| provider  | engine | status |
|-----------|--------|--------|
| `mock`    | stdlib silence @ 44.1 kHz, exact runtime | works offline, default |
| `acestep` | [ACE-Step 1.5](https://github.com/ace-step/ACE-Step) | adapter wired, needs the ACE-Step install |

## Security note

Reads/writes only inside the given `projects/<id>/` directory; the mock path
makes no network calls. The `acestep` adapter runs a local open-source model
on-device — nothing leaves the machine. No auth; not a network service.
Output is a local WAV; safe to keep in the project.

"""Music Forge — score synthesis for the Creative Minds pipeline.

Consumes the Image Forge package (total runtime) and the Story Forge package
(visual bible, for a deterministically-derived mood brief). Produces one
continuous score sized to the full story and reports/music-package.json for
video-forge.

All music-engine-specific code lives behind the MusicProvider abstraction
(providers.py). The mock provider is dependency-free (stdlib `wave`) and runs
offline; the ACE-Step adapter is gated on the engine being installed.
"""

__version__ = "0.1.0"

"""Music provider abstraction. ALL music-engine-specific code lives here.

- mock    : stdlib-only, writes a silent score of the exact runtime. Offline.
- acestep : ACE-Step 1.5 (open-source text-to-music). Native 44.1 kHz.

The real adapter shells out to the ACE-Step pipeline and raises CapabilityGap
when it is not installed, so the orchestrator surfaces a clear error.
"""

from abc import ABC, abstractmethod
from pathlib import Path

from .wavio import write_silence, duration_seconds


class CapabilityGap(Exception):
    """Raised by a provider that cannot run in this environment."""


class MusicProvider(ABC):
    name = "base"
    model = "unknown"
    sample_rate = 44100

    @abstractmethod
    def compose(self, prompt, seconds, out_path):
        """Compose `seconds` of music for the text `prompt` to `out_path` (WAV).
        Returns the actual duration in seconds."""

    def preflight(self):
        """Raise CapabilityGap if this provider cannot run here."""


class MockMusicProvider(MusicProvider):
    """Offline placeholder: a silent score of the exact total runtime. Keeps the
    final mux correct (full-length audio bed) until ACE-Step is connected."""

    name = "mock"
    model = "silence-44k"

    def compose(self, prompt, seconds, out_path):
        write_silence(out_path, max(1.0, float(seconds)), self.sample_rate)
        return duration_seconds(out_path)


class AceStepProvider(MusicProvider):
    """ACE-Step 1.5 via its Python pipeline (github.com/ace-step/ACE-Step).

    Adapter is wired but unverified against a live install — validate before
    relying on it. Generates an instrumental score of the requested length.
    """

    name = "acestep"
    model = "ace-step-1.5"
    sample_rate = 48000  # ACE-Step renders at 48 kHz

    def preflight(self):
        try:
            import acestep  # noqa: F401
        except ImportError as e:
            raise CapabilityGap(
                "ACE-Step not installed — clone github.com/ace-step/ACE-Step and "
                f"`pip install -e .` (missing: {e.name}). Or use --provider mock."
            )

    def compose(self, prompt, seconds, out_path):
        self.preflight()
        from acestep.pipeline_ace_step import ACEStepPipeline
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        # Auto-downloads the checkpoint on first run; auto-selects MPS on Apple
        # Silicon. cpu_offload keeps the 3.5B weights in system RAM and streams
        # to the accelerator — essential on unified-memory Macs (float32 on MPS
        # would otherwise OOM). lyrics="[inst]" -> instrumental (no vocals).
        pipe = ACEStepPipeline(cpu_offload=True)
        pipe(prompt=prompt, lyrics="[inst]", audio_duration=float(seconds),
             save_path=str(out_path), format="wav")
        return duration_seconds(out_path)


class MusicGenProvider(MusicProvider):
    """MusicGen (Meta) via mlx-audiocraft — the native Apple-Silicon MLX port
    (plain audiocraft is broken on MPS). Runs offline once weights are cached.

    LICENCE: MusicGen weights are CC-BY-NC-4.0 — non-commercial use only. Fine
    for internal/experimental scores; not for commercially distributed output.

    MusicGen's attention window is 30 s; longer durations are produced by the
    library's own sliding-window continuation (extend_stride), so a 60 s score
    takes noticeably longer than real time but needs no extra handling here.
    """

    name = "musicgen"
    model = "facebook/musicgen-small"
    sample_rate = 32000  # MusicGen renders at 32 kHz

    def preflight(self):
        try:
            import mlx_audiocraft  # noqa: F401
        except ImportError as e:
            raise CapabilityGap(
                "mlx-audiocraft not installed — `pip install mlx-audiocraft` in "
                f"music-forge/.venv (missing: {e.name}). Or use --provider mock."
            )

    def compose(self, prompt, seconds, out_path):
        self.preflight()
        from mlx_audiocraft import MusicGen
        from mlx_audiocraft.utils import audio_write
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        model = MusicGen.get_pretrained(self.model)
        model.set_generation_params(duration=max(1.0, float(seconds)))
        wav = model.generate([prompt])  # [B, C, T] mlx array
        # audio_write takes a path WITHOUT extension and appends the format.
        audio_write(str(out_path.with_suffix("")), wav[0], self.sample_rate,
                    format="wav")
        return duration_seconds(out_path)


_REGISTRY = {"mock": MockMusicProvider, "acestep": AceStepProvider,
             "musicgen": MusicGenProvider}


def get_provider(name):
    if name not in _REGISTRY:
        raise ValueError(f"unknown music provider '{name}' "
                         f"(available: {', '.join(_REGISTRY)})")
    return _REGISTRY[name]()

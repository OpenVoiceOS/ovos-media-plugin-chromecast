# AGENTS.md

## Purpose

Chromecast plugin. It casts `http` and `https` URLs to a Chromecast with `pychromecast`. It supplies a remote audio and a remote video backend for ovos-media (`opm.media.audio`, `opm.media.video`), an audio service for the legacy ovos-audio (`mycroft.plugin.audioservice`), and a setup command.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_media_plugin_chromecast/media.py` | `ChromecastBaseService`, `ChromecastOCPAudioService`, `ChromecastOCPVideoService` |
| `ovos_media_plugin_chromecast/ccast.py` | `CastListener` (mDNS discovery) and `MediaStatusListener` (device status to callbacks) |
| `ovos_media_plugin_chromecast/audio.py` | Legacy `ChromecastAudioService` and `load_service` |
| `ovos_media_plugin_chromecast/autoconfigure.py` | `ovos-chromecast-autoconfigure` |
| `ovos_media_plugin_chromecast/version.py` | Version block. The release workflows write it. |
| `test/` | Tests. `conftest.py` puts fake `pychromecast` and `zeroconf` modules in `sys.modules`. |
| `docs/` | User docs, start at `docs/index.md` |

## Test and lint

`.github/workflows/build_tests.yml` installs the package with the `test` extra and runs `pytest` on `test/`. Locally:

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/
```

`.github/workflows/lint.yml` runs `ruff check`.

The docs tables have their own check, which no workflow runs:

```bash
python3 docs/check_examples.py
```

## Rules

- Never edit `version.py`.
- `media.py` reads `media_controller` and `media_controller.status` directly, not through a local name. It reads only attributes of them that the installed `pychromecast` has (`test/test_pychromecast_api.py`).
- The audio backend ignores a video start, and the video backend ignores an audio start (`test/test_track_guard.py`).
- A backend with no `identifier` raises `ValueError` (`test/test_backends.py`).
- The media backends report playback only from the `MediaStatusListener` callbacks, through `self.report` and `self.report_track_end`. The command methods report nothing.
- `stop()` belongs to the `MediaBackend` template. Implement `_stop()`.
- A change to a config key, an event or a legacy call updates the page in `docs/` in the same PR.

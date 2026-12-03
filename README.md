# ovos-media-plugin-chromecast
<!-- agent-hint
covers: what the plugin does, install, the smallest working config, links into docs/
source: pyproject.toml, ovos_media_plugin_chromecast/media.py
generated: no
verify: grep -q '^ovos-media-audio-plugin-chromecast = ' pyproject.toml && grep -q '^ovos-chromecast-autoconfigure = ' pyproject.toml && grep -q '"module": "ovos-media-audio-plugin-chromecast"' README.md && grep -q "self.identifier = self.config\['identifier'\]" ovos_media_plugin_chromecast/media.py && python3 -c "import json,re; [json.loads(b) for b in re.findall(r'\x60\x60\x60json\n(.*?)\x60\x60\x60', open('README.md').read(), re.S)]"
see: docs/index.md
-->

This plugin casts audio and video URLs to a Chromecast device with `pychromecast`. The Chromecast fetches and plays the stream, not the plugin. [ovos-media](https://github.com/OpenVoiceOS/ovos-media) loads it as a remote audio backend and a remote video backend. The legacy `ovos-audio` service loads it as an audio service.

## Install

```bash
uv pip install --prerelease=allow ovos-media-plugin-chromecast
ovos-chromecast-autoconfigure
```

Real playback needs a Chromecast that is on and on the same local network. See [System requirements](docs/requirements.md).

## Smallest config

`ovos-chromecast-autoconfigure` writes entries like this one to `~/.config/mycroft/mycroft.conf`. `Living Room TV` is the name that the Chromecast announces.

```json
{
  "media": {
    "preferred_audio_services": ["chromecast-living-room-tv"],
    "audio_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-audio-plugin-chromecast",
        "identifier": "Living Room TV"
      }
    }
  }
}
```

The backend is remote, so ovos-media loads it only from an `audio_players` or `video_players` entry. The name in `preferred_audio_services` is the key of that entry.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order of all pages |
| [System requirements](docs/requirements.md) | The device, the network and what the tests cover |
| [Configuration](docs/configuration.md) | Every key that the plugin reads, with its default |
| [Playback events](docs/events.md) | Which `PlaybackEvent` the plugin reports, and when |
| [Legacy ovos-audio](docs/legacy-audio.md) | The `mycroft.plugin.audioservice` entry point |
| [Known limits](docs/limits.md) | Limits, with links to the open issues |

## License

Apache-2.0. See [LICENSE](LICENSE).

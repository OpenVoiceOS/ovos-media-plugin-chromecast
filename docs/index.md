# ovos-media-plugin-chromecast documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

This plugin lets ovos-media and ovos-audio play `http` and `https` media on a Chromecast.

The plugin supplies 3 backends: `ovos-media-audio-plugin-chromecast`, `ovos-media-video-plugin-chromecast` and the legacy `ovos_chromecast`. It also installs the command `ovos-chromecast-autoconfigure`.

## Quickstart

```bash
uv pip install --prerelease=allow ovos-media-plugin-chromecast
ovos-chromecast-autoconfigure
```

The command finds the Chromecast devices on the local network and writes an `audio_players` and a `video_players` entry for each one. Restart ovos-media after it.

## Pages

| Page | What you get there |
| :--- | :--- |
| [System requirements](requirements.md) | The device, the network, the URI schemes and what the tests cover |
| [Configuration](configuration.md) | Every key that the plugin reads, with its default and the line that reads it |
| [Playback events](events.md) | Which `PlaybackEvent` the plugin reports, and the device status behind each one |
| [Legacy ovos-audio](legacy-audio.md) | The `mycroft.plugin.audioservice` entry point and its config |
| [Known limits](limits.md) | Limits, with links to the open issues |

## Related pages in ovos-media

- [Playback backends](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backends.md)
- [Backend events](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backend-events.md)
- [Configuration reference](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md)
- [Ecosystem](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/ecosystem.md)

# Configuration
<!-- agent-hint
covers: every config key that the chromecast plugin reads, with its default and the line that reads it, and what ovos-chromecast-autoconfigure writes
source: ovos_media_plugin_chromecast/media.py:ChromecastBaseService.__init__, ovos_media_plugin_chromecast/autoconfigure.py:main
generated: no
verify: f=ovos_media_plugin_chromecast/autoconfigure.py; grep -q "self.identifier = self.config\['identifier'\]" ovos_media_plugin_chromecast/media.py && grep -q 'raise ValueError("Chromecast identifier not set!")' ovos_media_plugin_chromecast/media.py && grep -q 'normd = d.lower().replace(" ", "-").strip()' $f && grep -q '"aliases": \[d.replace("-", " ")\]' $f && python3 -c "import json,re; [json.loads(b) for b in re.findall(r'\x60\x60\x60json\n(.*?)\x60\x60\x60', open('docs/configuration.md').read(), re.S)]"
see: events.md
-->

This page lists every key that the plugin reads from its config entry, and shows the config that `ovos-chromecast-autoconfigure` writes.

## Example

For a device that announces the name `Living Room TV`, `ovos-chromecast-autoconfigure` writes these entries:

```json
{
  "media": {
    "audio_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-audio-plugin-chromecast",
        "identifier": "Living Room TV",
        "aliases": ["Living Room TV"],
        "active": true
      }
    },
    "video_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-video-plugin-chromecast",
        "identifier": "Living Room TV",
        "aliases": ["Living Room TV"],
        "active": true
      }
    }
  },
  "Audio": {
    "backends": {
      "chromecast-living-room-tv": {
        "type": "ovos_chromecast",
        "identifier": "Living Room TV",
        "active": true
      }
    }
  }
}
```

To make this device the first choice, add `"preferred_audio_services": ["chromecast-living-room-tv"]` or `"preferred_video_services": ["chromecast-living-room-tv"]` to the `media` block. ovos-media matches the name of a backend (the entry key) or one of its `aliases`, so `"Living Room TV"` works too.

## Steps

1. Run `ovos-chromecast-autoconfigure`. It writes `~/.config/mycroft/mycroft.conf`.
2. When it finds more than one device, the command asks for a default. It writes an `audio_players` and a `video_players` entry for each device, and an `Audio.backends` entry only for the default device.
3. Restart ovos-media. It reads the `*_players` entries once at start-up.

The entry key is `chromecast-` plus the device name in lower case, with spaces changed to `-`. The alias is the device name with `-` changed to spaces.

The backends are remote backends. ovos-media never loads a remote backend by itself, so the `*_players` entry is necessary. The ovos-media [Configuration reference](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md) describes the `media` block in full.

## Reference

### Entry-point names

| Group | Name | Object |
| :--- | :--- | :--- |
| `opm.media.audio` | `ovos-media-audio-plugin-chromecast` | `ovos_media_plugin_chromecast.media:ChromecastOCPAudioService` |
| `opm.media.video` | `ovos-media-video-plugin-chromecast` | `ovos_media_plugin_chromecast.media:ChromecastOCPVideoService` |
| `mycroft.plugin.audioservice` | `ovos_chromecast` | module `ovos_media_plugin_chromecast.audio`, see [Legacy ovos-audio](legacy-audio.md) |
| console script | `ovos-chromecast-autoconfigure` | `ovos_media_plugin_chromecast.autoconfigure:main` |

### Plugin keys

| Key | Default | Effect | Read at |
| :--- | :--- | :--- | :--- |
| `identifier` | none (required) | The friendly name of the Chromecast. With no `identifier`, the constructor raises `ValueError("Chromecast identifier not set!")` and the backend does not load. | `ChromecastBaseService.__init__`: `self.config['identifier']` |

The plugin reads no other key. Volume ducking calls `volume_down()` and `volume_up()` of `pychromecast`, with their default step.

---
[← System requirements](requirements.md) · [Home](index.md) · [Playback events →](events.md)

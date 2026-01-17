# Device Name Template

This is a template for contributing new device configurations to the project.

## Hardware Overview

| Feature | Value |
|---------|-------|
| Board | ESP32-S3-DevKitC-1 |
| Display | 240x280 ST7789V LCD |
| Touch | CST816 Capacitive |
| Audio | ES7210 ADC + ES8311 DAC |
| Additional | LED Ring, Buttons, etc. |

## Prerequisites

- [ ] ESPHome 2025.5.0 or newer
- [ ] Home Assistant with timer entities configured
- [ ] Device assigned to an area in Home Assistant
- [ ] Timer entity name matches area ID (e.g., `timer.kitchen` for area `kitchen`)

## Configuration

### Code Block Markers

This project uses literate programming. Code blocks are marked with special comments:

```yaml
# file: esphome/examples/device-name.yaml
# section: substitutions
```

The `extract_configs.py` script extracts these blocks into standalone YAML files.

### Section Order

Sections are assembled in this order:
1. `substitutions`
2. `esphome`
3. `esp32`
4. `packages` (includes timer_base.yaml)
5. `external_components` (if needed)
6. `api`
7. `ota`
8. `wifi`
9. `logger`
10. `i2c`
11. `spi`
12. `audio` (i2s_audio, audio_adc, audio_dac, microphone, speaker, media_player)
13. `wake_word` (micro_wake_word, voice_assistant)
14. `sensors`
15. `text_sensors`
16. `binary_sensors`
17. `switches`
18. `globals`
19. `scripts`
20. `images`
21. `fonts`
22. `colors`
23. `display`

## Substitutions

```yaml
# file: esphome/examples/device-name.yaml
# section: substitutions
substitutions:
  device_name: "${timer_area}-voice-assistant"
  friendly_name: "${timer_area} Voice Assistant"

  # REQUIRED: Set this to match your HA area and timer entity
  timer_area: "kitchen"

  # Display settings
  display_width: "240"
  display_height: "280"

  # Voice assistant phase IDs
  voice_assist_idle_phase_id: "1"
  voice_assist_listening_phase_id: "2"
  voice_assist_thinking_phase_id: "3"
  voice_assist_replying_phase_id: "4"
  voice_assist_not_ready_phase_id: "10"
  voice_assist_error_phase_id: "11"
  voice_assist_muted_phase_id: "12"
  voice_assist_timer_finished_phase_id: "20"

  # Font configuration
  font_family: Figtree
  font_glyphsets: "GF_Latin_Core"
```

## ESPHome Core

```yaml
# file: esphome/examples/device-name.yaml
# section: esphome
esphome:
  name: ${device_name}
  friendly_name: ${friendly_name}
  min_version: 2025.5.0
  on_boot:
    priority: 600
    then:
      - script.execute: draw_display
```

## Packages

```yaml
# file: esphome/examples/device-name.yaml
# section: packages
packages:
  timer_base: !include ../packages/timer_base.yaml
```

## Additional Sections

Add remaining sections following the order above. Key points:

1. **Remove personality elements**: No GLaDOS quotes, custom wake words, or personality images
2. **Use substitutions**: Use `${timer_area}` for area-specific references
3. **Generic images**: Use ESPHome's default voice assistant images
4. **Standard wake words**: Use `okay_nabu` or other standard wake words

## Testing Checklist

- [ ] `esphome config` validates successfully
- [ ] Device connects to Home Assistant
- [ ] "Set a 1 minute timer" starts timer
- [ ] Display shows countdown
- [ ] Timer alarm sounds when complete
- [ ] "Cancel the timer" stops alarm
- [ ] Timer persists across device restart (HA reconnection)

## Contributing

1. Copy this template
2. Fill in all sections with your device's configuration
3. Test thoroughly
4. Submit a PR with:
   - The new device documentation file
   - Any required package updates
   - Updates to the supported devices table in README.md

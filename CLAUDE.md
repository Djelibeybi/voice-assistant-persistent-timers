# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Voice Assistant Persistent Timers makes ESPHome voice assistant timers survive device restarts by moving timer state management from satellite devices to Home Assistant. The system uses HA's area infrastructure for automatic routing—a voice assistant in the `kitchen` area automatically controls `timer.kitchen`.

## Build and Validation Commands

```bash
# Install required tools (one-time setup)
uv tool install esphome
uv tool install zensical

# Extract ESPHome configs from literate documentation
python3 scripts/extract_configs.py

# Validate all configurations (ESPHome + YAML syntax)
./scripts/validate_configs.sh

# Validate a single ESPHome config
esphome config esphome/examples/<device>.yaml

# Build documentation
zensical build
```

## Literate Programming Model

**Device configurations are embedded in markdown documentation, not standalone YAML files.**

The `docs/devices/*.md` files contain the authoritative ESPHome configurations. Code blocks use special markers:

```yaml
# file: esphome/examples/device-name.yaml
# section: substitutions
substitutions:
  timer_area: "kitchen"
```

Running `python3 scripts/extract_configs.py` extracts these blocks and assembles them in the order defined by `SECTION_ORDER` in `scripts/extract_configs.py`. The generated files in `esphome/examples/` are auto-generated—**edit the markdown source, not the YAML output**.

## Architecture

```
Home Assistant (Source of Truth)
├── timer.<area> entities          → Persist timer state across restarts
├── sensor.<area>_timer_remaining  → Template sensor for satellite display
├── Intent scripts                 → Route voice commands via preferred_area_id
└── Automations                    → Trigger ESPHome services on timer events

ESPHome Satellite (Display Only)
├── timer_base.yaml package        → API services + HA sensor subscriptions
├── timer_display_lcd.yaml         → LCD progress bar rendering
├── timer_display_led_ring.yaml    → LED ring progress indicator
└── Voice assistant stubs          → Required to tell HA "timers supported"
```

**Key design point**: Satellites never store timer state locally. They subscribe to HA sensors for display and receive API calls for alarm triggers.

### Timer Entity Naming Convention

| Area | Timer Entity | Template Sensor | Helper |
|------|--------------|-----------------|--------|
| `kitchen` | `timer.kitchen` | `sensor.kitchen_timer_remaining_seconds` | `input_text.kitchen_timer_previous_state` |

## Code Organization

- `home-assistant/` - HA configuration files (timer entities, templates, intent scripts, automations)
- `home-assistant/custom_sentences/en/` - Custom voice command definitions
- `esphome/packages/` - Reusable ESPHome component packages
- `esphome/examples/` - **Auto-generated** device configs (from literate docs)
- `docs/devices/` - Device documentation with embedded configs (the source files)
- `docs/examples/` - Usage examples (dashboards, LED integrations)
- `scripts/` - Build and validation tooling

## CI/CD Pipeline

The `validate.yml` workflow runs on push/PR:
1. **validate-yaml**: Syntax checks for all HA and ESPHome YAML
2. **extract-and-validate**: Extracts configs from docs, validates with ESPHome CLI
3. **lint-markdown**: markdownlint (MD013, MD033, MD041 disabled)
4. **check-links**: Validates internal markdown links

If extraction produces different output than committed files, CI warns to run `extract_configs.py` and commit changes.

## Adding a New Device

1. Copy `docs/devices/_template.md` to `docs/devices/new-device.md`
2. Add code blocks with `# file:` and `# section:` markers
3. Run `python3 scripts/extract_configs.py` to generate YAML
4. Validate with `esphome config esphome/examples/new-device.yaml`
5. Update the device table in `README.md`

## Code Style

- **YAML**: 2-space indentation, descriptive comments for complex logic
- **Python**: PEP 8, type hints, format with `black` and `ruff`
- **Markdown**: One sentence per line, ATX headers, fenced code blocks with language hints
- **Commits**: Conventional commits (`feat:`, `fix:`, `docs:`, `chore:`)
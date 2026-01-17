#!/usr/bin/env python3
"""
Extract ESPHome configurations from literate documentation.

This script parses markdown files in docs/devices/ and extracts code blocks
marked with special comments into standalone YAML configuration files.

Usage:
    python3 scripts/extract_configs.py

Code Block Format:
    ```yaml
    # file: esphome/examples/device-name.yaml
    # section: substitutions
    substitutions:
      timer_area: "kitchen"
    ```
"""

import re
import sys
from collections import defaultdict
from pathlib import Path


# Section ordering for assembled files
SECTION_ORDER = [
    "substitutions",
    "esphome",
    "esp32",
    "packages",
    "external_components",
    "psram",
    "api",
    "ota",
    "wifi",
    "logger",
    "time",
    "interval",
    "button",
    "i2c",
    "spi",
    "qmi8658",
    "audio",
    "wake_word",
    "sensor",
    "text_sensor",
    "touchscreen",
    "binary_sensor",
    "output",
    "light",
    "switch",
    "select",
    "number",
    "globals",
    "script",
    "image",
    "font",
    "color",
    "display",
]


def extract_code_blocks(markdown_content: str) -> list[dict]:
    """
    Extract code blocks with file/section markers from markdown content.

    Args:
        markdown_content: Raw markdown text

    Returns:
        List of dicts with 'file', 'section', and 'content' keys
    """
    blocks = []

    # Pattern to match fenced code blocks
    code_block_pattern = re.compile(
        r"```(?:yaml|yml)\n(.*?)```", re.DOTALL | re.MULTILINE
    )

    # Pattern to extract file and section markers
    file_pattern = re.compile(r"^#\s*file:\s*(.+)$", re.MULTILINE)
    section_pattern = re.compile(r"^#\s*section:\s*(.+)$", re.MULTILINE)

    for match in code_block_pattern.finditer(markdown_content):
        content = match.group(1)

        file_match = file_pattern.search(content)
        section_match = section_pattern.search(content)

        if file_match and section_match:
            # Remove the marker comments from the content
            clean_content = file_pattern.sub("", content)
            clean_content = section_pattern.sub("", clean_content)
            clean_content = clean_content.strip()

            blocks.append(
                {
                    "file": file_match.group(1).strip(),
                    "section": section_match.group(1).strip(),
                    "content": clean_content,
                }
            )

    return blocks


def assemble_config(blocks: list[dict]) -> str:
    """
    Assemble code blocks into a complete YAML configuration.

    Args:
        blocks: List of extracted code blocks for a single file

    Returns:
        Complete YAML configuration as string
    """
    # Group blocks by section
    sections = defaultdict(list)
    for block in blocks:
        sections[block["section"]].append(block["content"])

    # Assemble in order
    output_parts = []
    output_parts.append(
        "# =============================================================================\n"
        "# Auto-generated from literate documentation\n"
        "# Do not edit directly - modify the source markdown instead\n"
        "# =============================================================================\n"
    )

    for section in SECTION_ORDER:
        if section in sections:
            output_parts.append(f"\n# --- {section} ---\n")
            output_parts.extend(sections[section])
            del sections[section]

    # Add any remaining sections not in the predefined order
    for section, contents in sections.items():
        output_parts.append(f"\n# --- {section} ---\n")
        output_parts.extend(contents)

    return "\n".join(output_parts)


def process_device_docs(docs_dir: Path, output_base: Path) -> dict[str, list[str]]:
    """
    Process all device documentation files and extract configurations.

    Args:
        docs_dir: Path to docs/devices/ directory
        output_base: Base path for output files

    Returns:
        Dict mapping output files to list of source files
    """
    results = defaultdict(list)

    # Find all markdown files in device docs
    for md_file in docs_dir.glob("*.md"):
        if md_file.name.startswith("_"):
            # Skip template and other underscore-prefixed files
            continue

        print(f"Processing: {md_file.name}")

        content = md_file.read_text()
        blocks = extract_code_blocks(content)

        if not blocks:
            print(f"  No extractable code blocks found")
            continue

        # Group blocks by output file
        files = defaultdict(list)
        for block in blocks:
            files[block["file"]].append(block)

        # Generate each output file
        for output_file, file_blocks in files.items():
            output_path = output_base / output_file

            print(f"  Extracting {len(file_blocks)} sections to: {output_file}")

            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Assemble and write configuration
            config = assemble_config(file_blocks)
            output_path.write_text(config)

            results[output_file].append(str(md_file.name))

    return results


def main():
    """Main entry point."""
    # Determine paths relative to script location
    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    docs_dir = project_root / "docs" / "devices"
    output_base = project_root

    if not docs_dir.exists():
        print(f"Error: Device docs directory not found: {docs_dir}")
        sys.exit(1)

    print(f"Extracting configurations from: {docs_dir}")
    print(f"Output base directory: {output_base}")
    print()

    results = process_device_docs(docs_dir, output_base)

    print()
    print("=" * 60)
    print("Extraction Summary")
    print("=" * 60)

    if not results:
        print("No configurations extracted.")
        print("Ensure device docs have code blocks with file: and section: markers.")
        sys.exit(1)

    for output_file, sources in sorted(results.items()):
        print(f"  {output_file}")
        for source in sources:
            print(f"    <- {source}")

    print()
    print(f"Total files generated: {len(results)}")
    print("Run ./scripts/validate_configs.sh to verify configurations")


if __name__ == "__main__":
    main()

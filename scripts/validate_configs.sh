#!/bin/bash
# =============================================================================
# Validate ESPHome Configurations
# =============================================================================
# This script runs esphome config on all extracted YAML files to verify
# they are syntactically correct.
#
# Usage:
#   ./scripts/validate_configs.sh
#
# Exit codes:
#   0 - All configurations valid
#   1 - One or more configurations failed validation
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

EXAMPLES_DIR="$PROJECT_ROOT/esphome/examples"
PACKAGES_DIR="$PROJECT_ROOT/esphome/packages"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

echo "=============================================="
echo "ESPHome Configuration Validation"
echo "=============================================="
echo

# Track results
TOTAL=0
PASSED=0
FAILED=0
FAILED_FILES=()

# Check if esphome is available
if ! command -v esphome &> /dev/null; then
    echo -e "${RED}Error: esphome command not found${NC}"
    echo "Install ESPHome with: uv tool install esphome"
    exit 1
fi

# Function to validate a single config
validate_config() {
    local config_file="$1"
    local relative_path="${config_file#$PROJECT_ROOT/}"

    echo -n "Validating: $relative_path ... "
    TOTAL=$((TOTAL + 1))

    # Create a temporary secrets file if it doesn't exist
    local secrets_file="$PROJECT_ROOT/esphome/examples/secrets.yaml"
    local created_secrets=false

    if [ ! -f "$secrets_file" ]; then
        cat > "$secrets_file" << 'EOF'
# Temporary secrets for validation
wifi_ssid: "test_ssid"
wifi_password: "test_password"
api_encryption_key: "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
ota_password: "test_ota_password"
ntp_servers:
  - "pool.ntp.org"
timezone: "UTC"
domain: ".local"
EOF
        created_secrets=true
    fi

    # Run validation
    local output
    local exit_code

    output=$(esphome config "$config_file" 2>&1) || exit_code=$?

    # Clean up temporary secrets
    if [ "$created_secrets" = true ]; then
        rm -f "$secrets_file"
    fi

    if [ -z "$exit_code" ] || [ "$exit_code" -eq 0 ]; then
        echo -e "${GREEN}PASSED${NC}"
        PASSED=$((PASSED + 1))
        return 0
    else
        echo -e "${RED}FAILED${NC}"
        FAILED=$((FAILED + 1))
        FAILED_FILES+=("$relative_path")

        # Show error details (first 20 lines)
        echo "  Error details:"
        echo "$output" | head -20 | sed 's/^/    /'
        if [ "$(echo "$output" | wc -l)" -gt 20 ]; then
            echo "    ... (truncated)"
        fi
        echo
        return 1
    fi
}

# Validate example configs
if [ -d "$EXAMPLES_DIR" ]; then
    echo "Checking example configurations..."
    echo
    for config in "$EXAMPLES_DIR"/*.yaml; do
        if [ -f "$config" ]; then
            validate_config "$config" || true
        fi
    done
else
    echo -e "${YELLOW}No examples directory found at: $EXAMPLES_DIR${NC}"
    echo "Run 'python3 scripts/extract_configs.py' first to generate examples."
    echo
fi

# Summary
echo
echo "=============================================="
echo "Validation Summary"
echo "=============================================="
echo "Total checked: $TOTAL"
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"

if [ $FAILED -gt 0 ]; then
    echo
    echo "Failed files:"
    for f in "${FAILED_FILES[@]}"; do
        echo -e "  ${RED}✗${NC} $f"
    done
    echo
    exit 1
else
    echo
    echo -e "${GREEN}All configurations valid!${NC}"
    exit 0
fi

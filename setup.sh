#!/usr/bin/env bash
# Run once at the start of every daily run: installs the brand fonts and checks the tools.
set -e
mkdir -p ~/.fonts && cp "$(dirname "$0")"/fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null
python3 -c "import playwright, PIL" && echo "setup ok"

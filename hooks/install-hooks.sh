#!/bin/bash
# Install git hooks for this project.
# Run once after cloning: bash hooks/install-hooks.sh

set -e

HOOKS_DIR=".git/hooks"

if [ ! -d "$HOOKS_DIR" ]; then
    echo "ERROR: Not in a git repository root. Run from project root."
    exit 1
fi

cp hooks/pre-commit "$HOOKS_DIR/pre-commit"
chmod +x "$HOOKS_DIR/pre-commit"

cp hooks/post-pull "$HOOKS_DIR/post-merge"
chmod +x "$HOOKS_DIR/post-merge"

echo "Git hooks installed:"
echo "  pre-commit  -> runs security scan + tests"
echo "  post-merge  -> installs dependencies"

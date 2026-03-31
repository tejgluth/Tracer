#!/usr/bin/env bash
# scripts/install_lean.sh — Install Lean 4 and Mathlib for formal proofs
set -euo pipefail

echo "=== Installing Lean 4 ==="

# Install elan (Lean version manager)
if ! command -v elan &>/dev/null; then
    echo "[1/3] Installing elan (Lean version manager)..."
    curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y
    source "$HOME/.elan/env"
else
    echo "[1/3] elan already installed"
fi

# Install latest stable Lean 4
echo "[2/3] Installing Lean 4..."
elan install leanprover/lean4:stable
elan default leanprover/lean4:stable

# Verify
echo "[3/3] Verifying installation..."
lean --version

echo
echo "=== Lean 4 installed ==="
echo
echo "To check proofs:"
echo "  lean --check research/lean_proofs/lora_ihvp.lean"

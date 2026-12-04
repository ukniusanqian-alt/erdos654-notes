#!/bin/sh
# Usage: check_lean.sh <path to a built checkout of google-deepmind/formal-conjectures>
# Compiles the two Lean files of this directory inside that checkout.  Read-only for the checkout.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$1"
echo "== Erdos654ThirdFC.lean"
lake env lean "$HERE/Erdos654ThirdFC.lean"
echo "== Referee1.lean"
lake env lean "$HERE/Referee1.lean"
echo "== both files compiled"

#!/bin/sh
# Install the shared ailuracollective standard into a repository without
# GitHub Actions.
#
# The copy itself is the cli.adoption CLI, the same one the sync workflow calls.
# This wrapper only resolves the standards source and the Python interpreter,
# so the manifest stays the single source of truth.
#
# Uses uv when available: it runs the CLI in a cached ephemeral environment
# with pydantic and cyclopts. Otherwise it installs them into a temporary
# directory with pip when the chosen Python lacks them.
#
# Works on any POSIX shell, including Git Bash, WSL and MSYS2 on Windows.

set -eu

REPOSITORY=ailuracollective/standards
REF=main
SOURCE=
TARGET=.
TMP=
DEPS=

usage() {
  cat <<'EOF'
usage: install.sh [TARGET] [--ref REF | --source DIR] [--] [ADOPT OPTIONS]

Copy the shared ailuracollective standard into TARGET (default: .).

Uses uv when available; otherwise installs pydantic and cyclopts with pip
if they are missing.

  --ref REF      standards revision to download (default: main)
  --source DIR   use a local standards checkout instead of downloading
  -h, --help     show this help

ADOPT OPTIONS are passed to the adoption CLI; with none, --write is used.
Common ones: --check, --write, --opt-in NAME, --apply-reconciled, --diff.
EOF
}

# Invoked by the trap below.
# shellcheck disable=SC2329
cleanup() {
  [ -z "$TMP" ] || rm -rf "$TMP"
  [ -z "$DEPS" ] || rm -rf "$DEPS"
}
trap cleanup EXIT HUP INT TERM

while [ $# -gt 0 ]; do
  case "$1" in
    --ref)
      [ $# -ge 2 ] || { echo "error: --ref needs a value" >&2; exit 2; }
      REF=$2
      shift 2
      ;;
    --source)
      [ $# -ge 2 ] || { echo "error: --source needs a value" >&2; exit 2; }
      SOURCE=$2
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      break
      ;;
    --*)
      break
      ;;
    *)
      TARGET=$1
      shift
      ;;
  esac
done

if [ $# -eq 0 ]; then
  set -- --write
fi

download() {
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO- "$1"
  else
    echo "error: curl or wget is required to download the standard" >&2
    exit 1
  fi
}

if [ -z "$SOURCE" ]; then
  # CDPATH= keeps a user CDPATH from polluting the command substitution.
  # shellcheck disable=SC1007
  script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
  if [ -f "$script_dir/../cli/adoption/cli.py" ] && [ -f "$script_dir/../.ailura/standards/adoption.toml" ]; then
    # shellcheck disable=SC1007
    SOURCE=$(CDPATH= cd -- "$script_dir/.." && pwd)
  else
    command -v tar >/dev/null 2>&1 || {
      echo "error: tar is required to unpack the standard" >&2
      exit 1
    }
    TMP=$(mktemp -d)
    echo "Downloading $REPOSITORY@$REF..."
    download "https://github.com/$REPOSITORY/archive/$REF.tar.gz" |
      tar -xz -C "$TMP" --strip-components=1
    SOURCE=$TMP
  fi
fi

if [ ! -f "$SOURCE/cli/adoption/cli.py" ]; then
  echo "error: $SOURCE is not a standards checkout (cli/adoption/cli.py missing)" >&2
  exit 1
fi

PYTHON=${PYTHON:-}
if [ -z "$PYTHON" ]; then
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 &&
      "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
      PYTHON=$candidate
      break
    fi
  done
fi
if [ -z "$PYTHON" ]; then
  echo "error: Python 3.11+ not found; install it or set PYTHON to its path" >&2
  exit 1
fi

status=0
if command -v uv >/dev/null 2>&1; then
  # --no-project keeps the checkout's own .venv untouched; the versions match
  # the `scripts` group in pyproject.toml.
  PYTHONPATH="$SOURCE${PYTHONPATH:+:$PYTHONPATH}" \
    uv run --no-project --with 'pydantic==2.13.5' --with 'cyclopts==5.8.0' \
    python -m cli.adoption.cli "$TARGET" "$@" || status=$?
else
  # The package lives at the standards checkout root; run it as a module.
  if ! "$PYTHON" -c 'import pydantic, cyclopts' >/dev/null 2>&1; then
    DEPS=$(mktemp -d)
    echo "Installing pydantic and cyclopts into $DEPS..."
    if ! "$PYTHON" -m pip install --quiet --disable-pip-version-check \
      --target "$DEPS" 'pydantic==2.13.5' 'cyclopts==5.8.0'; then
      echo "error: could not install pydantic and cyclopts with $PYTHON" >&2
      echo "       install them yourself or install uv and rerun" >&2
      exit 1
    fi
  fi
  PYTHONPATH="${DEPS:+$DEPS:}$SOURCE${PYTHONPATH:+:$PYTHONPATH}" \
    "$PYTHON" -m cli.adoption.cli "$TARGET" "$@" || status=$?
fi
exit "$status"

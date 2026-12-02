#!/data/data/com.termux/files/usr/bin/bash
set -eu

REPO_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PYTHON_BIN="$(command -v python3 || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "Install Python once with: pkg install python" >&2
  exit 1
fi

if [ -n "${PREFIX:-}" ]; then
  BIN_DIR="$PREFIX/bin"
else
  BIN_DIR="$HOME/.local/bin"
  mkdir -p "$HOME/.local/bin"
  RC="$HOME/.bashrc"
  touch "$RC"
  grep -Fq 'export PATH="$HOME/.local/bin:$PATH"' "$RC" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$RC"
fi

mkdir -p "$BIN_DIR"
WRAPPER="$BIN_DIR/gret"
{
  printf '%s\n' '#!/data/data/com.termux/files/usr/bin/sh'
  printf 'GRET_ROOT=%s\n' "'$REPO_ROOT'"
  printf 'PYTHON_BIN=%s\n' "'$PYTHON_BIN'"
  cat <<'EOF'
exec "$PYTHON_BIN" "$GRET_ROOT/compiler/gret.py" "$@"
EOF
} > "$WRAPPER"
chmod +x "$WRAPPER"

export PATH="$BIN_DIR:$PATH"
echo "Gret command installed: $WRAPPER"
echo "Run: gret filename.grt"
if [ -z "${PREFIX:-}" ]; then
  echo 'Open a new terminal or run: source ~/.bashrc'
fi

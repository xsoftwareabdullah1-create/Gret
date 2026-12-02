#!/data/data/com.termux/files/usr/bin/bash
set -eu

REPO_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PYTHON_BIN="$(command -v python3 || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "Gret needs Python 3. Install it with: pkg install python" >&2
  exit 1
fi

BIN_DIR="${PREFIX:-$HOME/.local}/bin"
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

echo "Installed Gret command: $WRAPPER"
case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "Add this to ~/.bashrc or ~/.zshrc: export PATH=\"$BIN_DIR:\$PATH\"" ;;
esac
echo "Try: gret examples/hello.grt"

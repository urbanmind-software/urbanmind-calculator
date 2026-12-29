#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=0.3.0~rc1
out="${1:-$(pwd)/dist}"
mkdir -p "$out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
pkg="$work/pkg"
mkdir -p "$pkg"/{DEBIAN,usr/bin,usr/share/urbanmind-calculator,usr/share/applications,usr/share/icons/hicolor/scalable/apps,usr/share/doc/urbanmind-calculator}
install -m 644 app.py desktop.py utilities.py finance.py engine.py analytics.py scientific_ui.py "$pkg/usr/share/urbanmind-calculator/"
install -m 644 LICENSE README.md "$pkg/usr/share/doc/urbanmind-calculator/"
cat > "$pkg/DEBIAN/control" <<EOF
Package: urbanmind-calculator
Version: $version
Section: math
Priority: optional
Architecture: all
Depends: python3 (>= 3.9), python3-tk
Maintainer: UrbanMind AI Labs
Description: UrbanMind Calculator
 Operacoes matematicas, trigonometria, memoria e historico de calculos.
EOF
cat > "$pkg/usr/bin/urbanmind-calculator" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /usr/share/urbanmind-calculator/app.py "$@"
EOF
chmod 755 "$pkg/usr/bin/urbanmind-calculator"
install -m 644 packaging/urbanmind-calculator.desktop "$pkg/usr/share/applications/"
install -m 644 packaging/urbanmind-calculator.svg "$pkg/usr/share/icons/hicolor/scalable/apps/"
dpkg-deb --root-owner-group --build "$pkg" "$out/urbanmind-calculator_0.3.0-rc1_all.deb"

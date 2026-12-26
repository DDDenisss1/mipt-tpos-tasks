#!/bin/bash
set -e

PACKAGE="wiki-collocations"
VERSION="1.0"
# Собираем во временном каталоге Linux: на Windows/WSL bind mount права могут быть 0777.
BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT
chmod 0755 "$BUILD_DIR"

mkdir -p "$BUILD_DIR/DEBIAN"
mkdir -p "$BUILD_DIR/opt/$PACKAGE"
mkdir -p dist

install -m 0644 project/task2_df.py "$BUILD_DIR/opt/$PACKAGE/"
install -m 0644 project/articles.tsv "$BUILD_DIR/opt/$PACKAGE/"
install -m 0644 project/stop_words.txt "$BUILD_DIR/opt/$PACKAGE/"
install -m 0644 requirements.txt "$BUILD_DIR/opt/$PACKAGE/"

# Architecture: all, так как приложение не зависит от архитектуры процессора
cat > "$BUILD_DIR/DEBIAN/control" <<EOF
Package: $PACKAGE
Version: $VERSION
Architecture: all
Maintainer: Denis Bessmertnyi
Depends: python3, python3-venv, openjdk-17-jdk-headless
Description: Text collocations extraction using PySpark and NPMI
EOF

# Собираем DEB-пакет с владельцем root без запуска сборки от root
dpkg-deb --root-owner-group --build "$BUILD_DIR" \
    "dist/${PACKAGE}_${VERSION}_all.deb"

#!/bin/bash
set -e

PACKAGE="wiki-collocations"
VERSION="1.0"
# Собираем во временном каталоге Linux: на Windows/WSL bind mount права могут быть 0777.
RPM_DIR="$(mktemp -d)"
trap 'rm -rf "$RPM_DIR"' EXIT
chmod 0755 "$RPM_DIR"

mkdir -p "$RPM_DIR"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
mkdir -p dist

install -m 0644 project/task2_df.py "$RPM_DIR/SOURCES/"
install -m 0644 project/articles.tsv "$RPM_DIR/SOURCES/"
install -m 0644 project/stop_words.txt "$RPM_DIR/SOURCES/"
install -m 0644 requirements.txt "$RPM_DIR/SOURCES/"

# BuildArch: noarch, так как приложение не зависит от архитектуры процессора
cat > "$RPM_DIR/SPECS/$PACKAGE.spec" <<'EOF'
Name: wiki-collocations
Version: 1.0
Release: 1
Summary: Text collocations extraction
License: Unspecified
BuildArch: noarch
Requires: java-11-openjdk-headless

%description
Text collocations extraction using PySpark and NPMI.

%install
mkdir -p %{buildroot}/opt/wiki-collocations
cp %{_sourcedir}/task2_df.py %{buildroot}/opt/wiki-collocations/
cp %{_sourcedir}/articles.tsv %{buildroot}/opt/wiki-collocations/
cp %{_sourcedir}/stop_words.txt %{buildroot}/opt/wiki-collocations/
cp %{_sourcedir}/requirements.txt %{buildroot}/opt/wiki-collocations/

%files
/opt/wiki-collocations/
EOF

# Собираем RPM-пакет, используя созданный каталог вместо стандартного
rpmbuild -bb \
    --define "_topdir $RPM_DIR" \
    "$RPM_DIR/SPECS/$PACKAGE.spec"

cp "$RPM_DIR"/RPMS/noarch/*.rpm dist/

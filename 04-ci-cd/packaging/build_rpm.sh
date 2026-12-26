#!/bin/bash
set -e

PACKAGE="wiki-collocations"
VERSION="1.0"
RPM_DIR="$(pwd)/build/rpm"

rm -rf "$RPM_DIR"

mkdir -p "$RPM_DIR"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
mkdir -p dist

cp project/task2_df.py "$RPM_DIR/SOURCES/"
cp project/articles.tsv "$RPM_DIR/SOURCES/"
cp project/stop_words.txt "$RPM_DIR/SOURCES/"
cp requirements.txt "$RPM_DIR/SOURCES/"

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
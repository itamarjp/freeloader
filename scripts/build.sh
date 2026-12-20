#!/usr/bin/env bash
# Builda todos os specs em specs/<pacote>/<pacote>.spec para o Fedora do container atual.
# Uso: scripts/build.sh <dir-saida> [dir-do-repo-publicado]
# Pula pacotes cuja NVR já existe no repo publicado (passado no 2º argumento).
set -euo pipefail

OUT=$(realpath -m "${1:?informe o diretório de saída}")
PUBLISHED=${2:-}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ARCH=$(uname -m)
REL=$(rpm -E %fedora)
mkdir -p "$OUT/$ARCH" "$OUT/SRPMS"

for spec in "$ROOT"/specs/*/*.spec; do
  pkgdir=$(dirname "$spec")
  # NVR do SRPM (ex.: foo-1.0-1.fc45)
  nvr=$(rpmspec -q --srpm --qf '%{name}-%{version}-%{release}\n' "$spec" | head -1)
  # primeiro RPM binário que o spec gera nesta arquitetura (ex.: foo-1.0-1.fc45.x86_64.rpm)
  first=$(rpmspec -q --builtrpms --qf '%{name}-%{version}-%{release}.%{arch}.rpm\n' "$spec" | head -1)
  if [[ -n "$PUBLISHED" && -f "$PUBLISHED/fedora/$REL/$ARCH/Packages/$first" ]]; then
    echo "==> $nvr ($ARCH) já publicado, pulando"
    continue
  fi
  echo "==> Buildando $nvr"
  top=$(mktemp -d)
  mkdir -p "$top"/{SOURCES,SPECS,BUILD,RPMS,SRPMS}
  cp -a "$pkgdir"/. "$top/SOURCES/"
  # baixa Source/Patch remotos (URLs) que não estão no git
  spectool -g -C "$top/SOURCES" "$spec"
  dnf -y builddep "$spec"
  rpmbuild -ba --define "_topdir $top" "$spec"
  find "$top/RPMS" -name '*.rpm' -exec cp -v {} "$OUT/$ARCH/" \;
  cp -v "$top"/SRPMS/*.src.rpm "$OUT/SRPMS/"
  rm -rf "$top"
done

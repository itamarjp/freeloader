#!/usr/bin/env bash
# Assina os RPMs, copia para o repo publicado e regenera os metadados.
# Uso: scripts/publish.sh <dir-com-artefatos> <dir-do-site>
# Artefatos esperados: <dir>/fedora-<versão>/<arch|SRPMS>/*.rpm
# Requer: GPG_KEY_ID no ambiente e a chave privada já importada no gpg.
set -euo pipefail

ART=$(realpath "${1:?}"); SITE=$(realpath -m "${2:?}")
: "${GPG_KEY_ID:?defina GPG_KEY_ID}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)

cat > ~/.rpmmacros <<MACROS
%_gpg_name $GPG_KEY_ID
%_openpgp_sign_id $GPG_KEY_ID
MACROS

shopt -s nullglob
for reldir in "$ART"/fedora-*; do
  rel=${reldir##*/fedora-}
  for sub in "$reldir"/*; do
    name=${sub##*/}
    dest="$SITE/fedora/$rel/$name"
    mkdir -p "$dest/Packages"
    rpms=("$sub"/*.rpm)
    (( ${#rpms[@]} )) || continue
    rpmsign --addsign "${rpms[@]}"
    cp -v "${rpms[@]}" "$dest/Packages/"
  done
done

# regenera metadados de todos os repos e assina o repomd.xml
for repodir in "$SITE"/fedora/*/*/; do
  createrepo_c --update "$repodir"
  rm -f "$repodir/repodata/repomd.xml.asc"
  gpg --batch --yes --detach-sign --armor -u "$GPG_KEY_ID" "$repodir/repodata/repomd.xml"
done

# chave pública e .repo na raiz do site
gpg --armor --export "$GPG_KEY_ID" > "$SITE/RPM-GPG-KEY-freeloader"
sed 's#gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-freeloader#gpgkey=https://itamarjp.github.io/freeloader/RPM-GPG-KEY-freeloader#' \
  "$ROOT/specs/freeloader-release/freeloader.repo" > "$SITE/freeloader.repo"
touch "$SITE/.nojekyll"

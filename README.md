# freeloader

Repositório RPM próprio para Fedora (sem COPR). Os specs ficam na branch `main`;
o GitHub Actions builda os pacotes, assina com GPG, gera os metadados com
`createrepo_c` e publica na branch `gh-pages`, servida pelo GitHub Pages em
https://itamarjp.github.io/freeloader/.

## Usar o repositório

```bash
sudo dnf config-manager addrepo --from-repofile=https://itamarjp.github.io/freeloader/freeloader.repo
# ou, depois do primeiro build:
sudo dnf install https://itamarjp.github.io/freeloader/fedora/$(rpm -E %fedora)/x86_64/Packages/freeloader-release-1-1.fc$(rpm -E %fedora).noarch.rpm
```

## Estrutura

```
specs/<pacote>/<pacote>.spec   # um diretório por pacote, com patches/fontes locais
scripts/build.sh               # builda todos os specs no container Fedora atual
scripts/publish.sh             # assina, copia para o site e roda createrepo_c
.github/workflows/build.yml    # matriz Fedora 44/45/Rawhide x86_64, publica no gh-pages
```

Publicado no `gh-pages`:

```
fedora/<versão>/x86_64/Packages/*.rpm  + repodata/ (repomd.xml.asc assinado)
fedora/<versão>/SRPMS/Packages/*.src.rpm
freeloader.repo
RPM-GPG-KEY-freeloader
```

## Adicionar um pacote

1. Crie `specs/<nome>/<nome>.spec`. `Source0` pode ser uma URL (o `spectool` baixa)
   ou um arquivo no mesmo diretório.
2. Abra um PR: o CI builda para cada versão do Fedora, sem publicar.
3. Ao fazer merge na `main`, o CI publica. Pacotes cuja versão-release já está
   publicada são pulados, então **suba o `Release:`** para republicar.

## Imagem de container do MyDNS

`containers/mydns/Containerfile` gera `ghcr.io/itamarjp/mydns` (Fedora minimal +
`mydns-mysql` deste repositório, com `dnf upgrade`). O workflow
`.github/workflows/container-mydns.yml` roda depois de cada publicação na `main`,
quando o Containerfile muda e toda segunda-feira. Tags: `latest`,
`<versão>-<release>.fc<N>`, a mesma com data e execução, e `sha-<commit>`.
O k3s-config fixa o digest de `latest` em `apps/mydns`.

O processo roda em primeiro plano (sem `-b`). Monte `/etc/mydns.conf`; o mydns
abre a porta 53 como root e troca para `user`/`group` do arquivo (padrão `nobody`).

## Configuração inicial (uma vez)

1. Gere uma chave de assinatura sem senha, só para o CI:
   ```bash
   gpg --batch --passphrase '' --quick-gen-key "Freeloader RPM <seu-email>" rsa4096 sign never
   gpg --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}'   # = GPG_KEY_ID
   ```
2. Em *Settings → Secrets and variables → Actions*, crie os secrets:
   - `GPG_PRIVATE_KEY`: saída de `gpg --armor --export-secret-keys <GPG_KEY_ID>`
   - `GPG_KEY_ID`: o fingerprint acima
3. Substitua `specs/freeloader-release/RPM-GPG-KEY-freeloader` pela chave pública
   (`gpg --armor --export <GPG_KEY_ID>`). O build desse pacote falha enquanto for o placeholder.
4. Depois do primeiro build na `main`, em *Settings → Pages*, escolha
   *Deploy from a branch* → `gh-pages` / `(root)`.

## Build local

```bash
podman run --rm -v $PWD:/src:Z registry.fedoraproject.org/fedora:45 bash -c \
  'dnf -y install rpm-build rpmdevtools dnf-plugins-core && cd /src && scripts/build.sh out/fedora-45'
```

## Versões do Fedora

A matriz fica em `.github/workflows/build.yml` (`fedora: ["44", "45", "rawhide"]`).
O Rawhide é publicado no diretório do número dele (hoje `fedora/46`), então quando
o Fedora 46 for lançado os pacotes já estão lá. Nessa hora, troque `"44"` por `"46"`
na matriz (e mantenha `"rawhide"`, que passa a ser o 47).

## Limites do GitHub Pages

Arquivos até 100 MB, site até ~1 GB e 100 GB/mês de tráfego. Se crescer além
disso, o mesmo `publish.sh` funciona para publicar num servidor próprio (rsync).

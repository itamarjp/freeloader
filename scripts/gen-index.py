#!/usr/bin/env python3
"""Gera index.html na raiz do site listando os pacotes publicados.

Uso: scripts/gen-index.py <dir-do-site>
"""
import html
import subprocess
import sys
from pathlib import Path

BASE_URL = "https://itamarjp.github.io/freeloader"


def summary(rpm: Path) -> str:
    try:
        return subprocess.run(
            ["rpm", "-qp", "--nosignature", "--qf", "%{SUMMARY}", str(rpm)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def split_nvra(filename: str):
    stem = filename[: -len(".rpm")]
    nvr, arch = stem.rsplit(".", 1)
    name, version, release = nvr.rsplit("-", 2)
    return name, f"{version}-{release}", arch


def version_key(rel: str):
    return (0, int(rel)) if rel.isdigit() else (1, 0)


def main(site: Path) -> None:
    releases = sorted(
        (d for d in (site / "fedora").glob("*") if d.is_dir()),
        key=lambda d: version_key(d.name), reverse=True,
    )
    sections = []
    for reldir in releases:
        rows = []
        for rpm in sorted(reldir.glob("*/Packages/*.rpm")):
            repo = rpm.parent.parent.name
            if repo == "SRPMS" or "-debuginfo-" in rpm.name or "-debugsource-" in rpm.name:
                continue
            name, vr, arch = split_nvra(rpm.name)
            link = f"fedora/{reldir.name}/{repo}/Packages/{rpm.name}"
            rows.append(
                f"<tr><td><a href=\"{html.escape(link)}\">{html.escape(name)}</a></td>"
                f"<td>{html.escape(vr)}</td><td>{html.escape(arch)}</td>"
                f"<td>{html.escape(summary(rpm))}</td></tr>"
            )
        if rows:
            sections.append(
                f"<h2>Fedora {html.escape(reldir.name)}</h2>\n<table>\n"
                "<tr><th>Pacote</th><th>Versão</th><th>Arq.</th><th>Descrição</th></tr>\n"
                + "\n".join(rows) + "\n</table>"
            )

    page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Freeloader: repositório RPM para Fedora</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #1d1d1f; line-height: 1.5; }}
  pre {{ background: #f4f4f6; padding: .8rem 1rem; border-radius: 6px; overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 2rem; }}
  th, td {{ text-align: left; padding: .35rem .6rem; border-bottom: 1px solid #e3e3e8; }}
  th {{ background: #f4f4f6; }}
  a {{ color: #2a5db0; }}
  footer {{ color: #6e6e73; font-size: .9rem; }}
</style>
</head>
<body>
<h1>Freeloader</h1>
<p>Repositório RPM para Fedora, com pacotes assinados com GPG.</p>

<h2>Como usar</h2>
<pre>sudo dnf config-manager addrepo --from-repofile={BASE_URL}/freeloader.repo
sudo dnf install freeloader-release</pre>
<p>Arquivos: <a href="freeloader.repo">freeloader.repo</a> ·
<a href="RPM-GPG-KEY-freeloader">RPM-GPG-KEY-freeloader</a> ·
<a href="https://github.com/itamarjp/freeloader">código no GitHub</a></p>

{chr(10).join(sections) or "<p>Nenhum pacote publicado ainda.</p>"}

<footer>Página gerada automaticamente pelo CI.</footer>
</body>
</html>
"""
    (site / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

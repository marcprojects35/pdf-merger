#!/usr/bin/env python3
"""Junta vários PDFs em um só, localmente, na ordem que você passar.

Nada sobe pra site conversor nenhum: os documentos ficam na sua máquina,
e o arquivo final preserva texto selecionável, links e marcadores —
não é uma foto das páginas.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


def merge(
    inputs: list[Path],
    output: Path,
    bookmarks: bool = False,
    force: bool = False,
) -> list[tuple[Path, int]]:
    """Mescla `inputs` em `output`. Retorna [(arquivo, nº de páginas)]."""
    if len(inputs) < 2:
        raise ValueError("passe pelo menos dois PDFs para juntar")
    if output.exists() and not force:
        raise FileExistsError(
            f"{output} já existe — use --force para sobrescrever"
        )
    resolved_output = output.resolve()
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"arquivo não encontrado: {path}")
        if path.resolve() == resolved_output:
            raise ValueError(
                "a saída não pode ser um dos arquivos de entrada: "
                f"{path} (você perderia o original)"
            )

    writer = PdfWriter()
    report: list[tuple[Path, int]] = []
    for path in inputs:
        try:
            reader = PdfReader(path)
        except PdfReadError as exc:
            raise ValueError(f"{path.name}: PDF inválido ou corrompido") from exc
        if reader.is_encrypted:
            raise ValueError(
                f"{path.name}: PDF protegido por senha — "
                "desbloqueie antes de juntar"
            )
        first_page = len(writer.pages)
        # append preserva links internos e os marcadores que já existiam
        writer.append(reader)
        if bookmarks:
            writer.add_outline_item(title=path.stem, page_number=first_page)
        report.append((path, len(reader.pages)))

    # grava num temporário e só troca no fim: se algo falhar no meio,
    # você não fica com um PDF final pela metade
    tmp = output.with_suffix(output.suffix + ".tmp")
    try:
        with tmp.open("wb") as fh:
            writer.write(fh)
        tmp.replace(output)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Junta vários PDFs em um só, na ordem passada."
    )
    parser.add_argument("inputs", nargs="+", type=Path, metavar="PDF",
                        help="arquivos na ordem em que devem entrar")
    parser.add_argument("-o", "--output", type=Path, default=Path("merged.pdf"),
                        help="arquivo final (padrão: merged.pdf)")
    parser.add_argument("--bookmarks", action="store_true",
                        help="cria um marcador por arquivo, com o nome dele")
    parser.add_argument("--force", action="store_true",
                        help="sobrescreve a saída se ela já existir")
    args = parser.parse_args(argv)

    try:
        report = merge(args.inputs, args.output,
                       bookmarks=args.bookmarks, force=args.force)
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1

    for path, pages in report:
        print(f"  {path.name}: {pages} página(s)")
    total = sum(pages for _, pages in report)
    print(f"pronto: {args.output} com {total} página(s) "
          f"de {len(report)} arquivo(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

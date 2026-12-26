"""Testes do pdf_merger: ordem, marcadores e proteções de escrita."""
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from pdf_merger import merge


def make_pdf(path: Path, pages: int) -> Path:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)  # A4 em pontos
    with path.open("wb") as fh:
        writer.write(fh)
    return path


def test_merge_respeita_ordem_e_soma_paginas(tmp_path):
    a = make_pdf(tmp_path / "contrato.pdf", 2)
    b = make_pdf(tmp_path / "anexo.pdf", 3)
    out = tmp_path / "final.pdf"

    report = merge([a, b], out)

    assert report == [(a, 2), (b, 3)]
    assert len(PdfReader(out).pages) == 5


def test_bookmarks_um_por_arquivo(tmp_path):
    a = make_pdf(tmp_path / "contrato.pdf", 2)
    b = make_pdf(tmp_path / "anexo.pdf", 1)
    out = tmp_path / "final.pdf"

    merge([a, b], out, bookmarks=True)

    titles = [item.title for item in PdfReader(out).outline]
    assert titles == ["contrato", "anexo"]


def test_nao_sobrescreve_sem_force(tmp_path):
    a = make_pdf(tmp_path / "a.pdf", 1)
    b = make_pdf(tmp_path / "b.pdf", 1)
    out = make_pdf(tmp_path / "final.pdf", 1)

    with pytest.raises(FileExistsError):
        merge([a, b], out)
    merge([a, b], out, force=True)
    assert len(PdfReader(out).pages) == 2


def test_saida_nao_pode_ser_entrada(tmp_path):
    a = make_pdf(tmp_path / "a.pdf", 1)
    b = make_pdf(tmp_path / "b.pdf", 1)

    with pytest.raises(ValueError, match="entrada"):
        merge([a, b], a, force=True)


def test_pdf_corrompido_erro_claro(tmp_path):
    a = make_pdf(tmp_path / "a.pdf", 1)
    bad = tmp_path / "quebrado.pdf"
    bad.write_bytes(b"isso nao e um pdf")

    with pytest.raises(ValueError, match="corrompido"):
        merge([a, bad], tmp_path / "final.pdf")

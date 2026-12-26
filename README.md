# pdf-merger

Junta vários PDFs em um só, na ordem que você passar, sem subir documento
nenhum pra site conversor. Contrato, anexo, comprovante: um comando e você
tem o arquivo único pra enviar.

## Uso

```bash
pip install -r requirements.txt

python pdf_merger.py contrato.pdf anexo.pdf -o final.pdf
python pdf_merger.py parte1.pdf parte2.pdf parte3.pdf -o livro.pdf --bookmarks
```

- A ordem dos arquivos na linha de comando é a ordem das páginas no final.
- `--bookmarks` cria um marcador por arquivo, com o nome dele, pra você
  navegar no PDF final sem rolar página por página.
- Sem `-o`, a saída é `merged.pdf`.
- Se a saída já existir, a ferramenta para e pede `--force`. Ela também
  recusa usar um dos arquivos de entrada como saída — você não perde o
  original por engano.

Saída de exemplo:

```text
  contrato.pdf: 2 página(s)
  anexo.pdf: 1 página(s)
pronto: final.pdf com 3 página(s) de 2 arquivo(s)
```

## Decisão técnica

A mescla usa o `append` do [pypdf](https://pypi.org/project/pypdf/), que
copia a estrutura interna do PDF em vez de renderizar as páginas. É isso
que preserva texto selecionável, links internos e os marcadores que cada
arquivo já tinha. Renderizar página como imagem (o caminho de bibliotecas
de rasterização) também "junta", mas destrói texto e link e incha o
arquivo — trade-off ruim pra documento.

O arquivo final é gravado num temporário e só substitui a saída quando a
escrita termina. Se algo falhar no meio, você não fica com um PDF pela
metade fingindo que está pronto.

PDF protegido por senha e PDF corrompido param a execução com erro claro,
nomeando o arquivo — nada de gerar um final silenciosamente incompleto.

## Testes

```bash
pip install pytest
python -m pytest test_pdf_merger.py -q
```

Os testes cobrem ordem e soma de páginas, um marcador por arquivo, a
proteção contra sobrescrever sem `--force`, a recusa de saída igual à
entrada e o erro claro pra PDF corrompido.

---

Ferramenta do [@marc4code](https://www.instagram.com/marc4code): uma
ferramenta pequena e útil por dia, código aberto aqui no GitHub.

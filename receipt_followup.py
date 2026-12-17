"""Triagem fictícia de recebimentos. A saída é somente um HTML local."""
import argparse
import csv
from collections import defaultdict
from html import escape
from pathlib import Path


def ler(pasta, nome, colunas):
    with (pasta / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, strict=True)
        if next(leitor, None) != list(colunas):
            raise ValueError(f"{nome}: cabeçalho inválido")
        for linha in leitor:
            campos = tuple(campo.strip() for campo in linha)
            if len(campos) != len(colunas) or not all(campos):
                raise ValueError(f"{nome}: linha {leitor.line_num} incompleta ou irregular")
            yield campos


def indexar(linhas):
    indice = defaultdict(set)
    for chave, *dados in linhas:
        indice[chave].add(tuple(dados))
    return indice


def triar(pasta):
    itens = indexar(ler(pasta, "itens.csv", ("item", "unidade", "expedido")))
    remessas = indexar(ler(pasta, "romaneios.csv", ("romaneio", "situacao")))
    vinculos = indexar(ler(pasta, "vinculos.csv", ("item", "romaneio", "recebido")))
    grupos, revisoes = defaultdict(list), {}
    for item in sorted(itens.keys() | vinculos.keys()):
        registros = itens.get(item, set())
        ligacoes = vinculos.get(item, set())
        if len(registros) != 1:
            revisoes[item] = "Item ausente ou cadastro conflitante"
            continue
        if len(ligacoes) != 1:
            revisoes[item] = "Vínculo ausente ou ambíguo"
            continue
        unidade, expedido = next(iter(registros))
        romaneio, recebido = next(iter(ligacoes))
        situacoes = remessas.get(romaneio, set())
        if situacoes not in ({("em_transito",)}, {("recebido",)}):
            revisoes[item] = "Romaneio ausente ou situação inconsistente"
            continue
        try:
            total, entregue = int(expedido), int(recebido)
            if not 0 <= entregue <= total or total == 0:
                raise ValueError
        except ValueError:
            revisoes[item] = "Quantidade inválida"
            continue
        if ("recebido",) in situacoes and entregue != total:
            revisoes[item] = "Romaneio encerrado com saldo"
            continue
        if entregue < total:
            grupos[unidade].append((item, romaneio, total, entregue, total - entregue))
    return dict(grupos), revisoes


def renderizar(grupos):
    secoes = []
    for unidade, itens in sorted(grupos.items()):
        linhas = "".join(
            "<tr>" + "".join(f"<td>{escape(str(valor))}</td>" for valor in item) + "</tr>"
            for item in itens
        )
        secoes.append(f"""<section><h2>{escape(unidade)}</h2>
<table><thead><tr><th>Item</th><th>Romaneio</th><th>Expedido</th><th>Recebido</th>
<th>Saldo</th></tr></thead><tbody>{linhas}</tbody></table></section>""")
    conteudo = "".join(secoes) or "<p>Nenhuma pendência apta para cobrança.</p>"
    return f"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><title>Conferência de recebimento</title>
<style>
body{{margin:0;background:#eef2f6;color:#182b3a;font:16px system-ui,sans-serif}}
main{{max-width:720px;margin:36px auto;padding:30px 36px;background:white;border-top:5px solid #176963;border-radius:12px}}
small,footer{{color:#466070}} h1{{margin:8px 0}} h2{{font-size:18px;margin:20px 0 8px}}
table{{width:100%;border-collapse:collapse}} th,td{{padding:9px 12px;text-align:left;border-bottom:1px solid #d9e4ea}}
th{{background:#e5f0ef}} td:last-child{{font-weight:700}} footer{{margin-top:22px}}
</style>
<main><small>DEMONSTRAÇÃO · DADOS FICTÍCIOS</small><h1>Conferência de recebimento</h1>
<p>Confira os itens expedidos com saldo em aberto e atualize o registro após a conferência.</p>
{conteudo}<footer>Prévia local para revisão. Nenhuma mensagem é enviada.</footer></main></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dados", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    try:
        grupos, revisoes = triar(args.dados)
        args.saida.write_text(renderizar(grupos), encoding="utf-8")
    except (OSError, ValueError, csv.Error) as erro:
        parser.exit(1, f"Erro: {erro}\n")
    for item, motivo in revisoes.items():
        print(f"{item}: {motivo}")


if __name__ == "__main__":
    main()

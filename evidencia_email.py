"""Gera evidência HTML local com dados integralmente fictícios."""
from datetime import date, timedelta
from html import escape
from pathlib import Path

STYLE = """
body{margin:0;background:#f4f6f8;color:#222;font:16px Calibri,Arial,sans-serif}
main{max-width:1080px;margin:24px auto;background:#fff;padding:24px;border:1px solid #d9dde3}
h1{font-size:25px;margin:0;background:#0b2e68;color:#fff;padding:14px 18px}
h2{font-size:20px;color:#1f4e78;margin:22px 0 9px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0 15px}
th,td{border:1px solid #d9dde3;padding:6px 8px;text-align:left}
th{background:#1f4e78;color:white} tr:nth-child(even) td{background:#f4f6f8}
.cards{display:flex;gap:12px;margin:12px 0}.cards div{flex:1;background:#eaf2f8;padding:12px;text-align:center;color:#243447}
.cards strong{display:block;font-size:21px;color:#0b2e68;margin-top:5px}
small,.note{color:#566573}.good{color:#196f3d}.bad{color:#943126}
footer{border-top:2px solid #3478c7;margin-top:22px;padding-top:12px;color:#566573}
"""

def tabela(colunas, linhas):
    cab = "".join(f"<th>{escape(c)}</th>" for c in colunas)
    corpo = "".join(
        "<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in linha) + "</tr>"
        for linha in linhas
    )
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{corpo}</tbody></table>"

def cards(pares):
    return '<div class="cards">' + "".join(
        f"<div>{escape(t)}<strong>{escape(str(v))}</strong></div>" for t, v in pares
    ) + "</div>"

def pagina(titulo, conteudo, faixa=True):
    cab = f"<h1>{escape(titulo)}</h1>" if faixa else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{escape(titulo)}</title>
<style>{STYLE}</style></head><body><main>{cab}{conteudo}
<footer><small>Dados fictícios · Exemplo demonstrativo</small><br>
Atenciosamente,<br><strong>Equipe de Operações</strong><br>Administração de Contratos</footer>
</main></body></html>
"""

def data(dia):
    return dia.strftime("%d/%m/%Y")

MATERIAIS = (
    ("PLT-3028", "Placa de identificação em alumínio, 120 × 80 mm, com furação lateral", "Un"),
    ("CHB-4810", "Chumbador galvanizado com porca e arruela, rosca M16", "Un"),
    ("CAB-7124", "Cabo de cobre flexível 0,6/1 kV, seção de 25 mm², isolação XLPE", "m"),
    ("LUV-2237", "Luva de proteção em vaqueta com reforço palmar, tamanho 9", "Par"),
    ("CON-6395", "Conector de derivação em bronze para condutor de 70 mm²", "Un"),
    ("ISO-3916", "Isolador de suspensão em vidro, engate concha-bola", "Un"),
    ("SUP-5702", "Suporte de aço galvanizado para eletrocalha de 150 mm", "Un"),
    ("TRM-4889", "Terminal de compressão em cobre estanhado para cabo de 50 mm²", "Un"),
    ("PER-8264", "Perfil perfurado em aço galvanizado, barra de três metros", "m"),
    ("ABR-2431", "Abraçadeira de aço inoxidável com fechamento por parafuso", "Un"),
)

def registros():
    return [
        (68320+i, "Geral" if i%3 else "Montagem eletromecânica", *MATERIAIS[i%len(MATERIAIS)],
         55 if i == 41 else 12 + i%29, 4 + i%7 if i%5 == 1 else 0)
        for i in range(132)
    ]

def amostrar(itens, limite=10):
    grupos = {}
    for item in itens:
        grupos.setdefault(item[4], []).append(item)
    ordenados = [sorted(grupo, key=lambda item: (-(item[-2]-item[-1]), item[0]))
                 for grupo in grupos.values()]
    resultado = []
    for indice in range(limite):
        for grupo in ordenados:
            if indice < len(grupo):
                resultado.append(grupo[indice])
                if len(resultado) == limite:
                    return resultado
    return resultado

def gerar():
    itens = registros()
    parciais = sum(0 < i[-1] < i[-2] for i in itens)
    dados = [(*i[:5], i[-2]-i[-1], "Recebido parcialmente" if i[-1] else "Aguardando recebimento")
             for i in amostrar(itens)]
    return pagina("Pendências de Recebimento de Materiais",
        "<p>Prezados,</p><p>Identificamos itens requisitados que permanecem aguardando recebimento "
        "ou foram recebidos parcialmente.</p>"
        + cards((("Total de itens pendentes",len(itens)),("Aguardando recebimento",len(itens)-parciais),
                 ("Recebidos parcialmente",parciais)))
        + tabela(("ID do item","Escopo","Código do material","Descrição","Unidade","Qtde. a Receber","Situação"),dados)
        + "<p>Solicitamos a verificação das pendências e a atualização dos recebimentos no sistema.</p>"
          "<p>Na operação, consulte o arquivo Excel anexo para ver todos os itens.</p>"
          "<p class='note'>Mensagem gerada automaticamente. Em caso de divergência, procure o suporte de sistemas.</p>")

if __name__ == "__main__":
    Path("exemplos/cobranca.html").write_text(gerar(), encoding="utf-8")

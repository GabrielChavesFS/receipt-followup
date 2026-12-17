# Automação de Cobrança de Recebimento

Materiais expedidos podem continuar com saldo em aberto até que o recebimento seja conferido e registrado. Para orientar a cobrança, é preciso cruzar o que saiu, a remessa correspondente e as quantidades já recebidas.

## Objetivo

Desenvolvi uma automação que consolida essas informações, identifica pendências e prepara cobranças por unidade responsável. A trilha de processamento permite acompanhar quais fontes foram usadas, como os registros foram agrupados e quais casos ficaram em revisão.

## Principais funcionalidades

- Validar as fontes e cruzar itens expedidos com vínculos e romaneios.
- Distinguir recebimento parcial, pendência integral e inconsistência de dados.
- Controlar vínculos repetidos para preservar as quantidades originais.
- Agrupar pendências e preparar notificações com planilha de apoio.
- Registrar a execução para acompanhar o processamento e investigar exceções.

## Fluxo de funcionamento

```mermaid
flowchart TD
    A[Capturar e validar fontes] --> B[Cruzar itens, vínculos e romaneios]
    B --> C[Conferir quantidades e calcular saldo]
    C --> D[Agrupar pendências por unidade]
    C --> E[Separar inconsistências para revisão]
    D --> F[Preparar cobranças e registrar execução]
```

## Exemplo de triagem

Os valores abaixo são fictícios e vêm dos CSVs da demonstração.

| Item | Caso | Decisão |
| --- | --- | --- |
| 68401 | 20 expedidos, nenhum recebido | Cobrar saldo de 20 |
| 68402 | 12 expedidos, 5 recebidos, vínculo repetido | Consolidar a duplicata e cobrar saldo de 7 uma vez |
| 68403 | 10 expedidos e 10 recebidos | Encerrar a triagem sem cobrança |
| 68404 | Vínculo aponta para romaneio ausente | Encaminhar para revisão |
| 68405 | 8 expedidos e 3 recebidos | Cobrar saldo de 5 na Unidade Vale |

## Prévia visual da cobrança

A prévia reúne os itens aptos à cobrança por unidade. A lista de revisão aparece separadamente no terminal.

Prévia de cobrança com os três totais de recebimento e uma amostra de materiais e saldos por unidade de medida.

![Prévia fictícia de cobrança com contagens de recebimento e amostra de materiais e saldos](docs/cobranca.png)

## Tecnologias e aplicações

| Ambiente | Tecnologia | Aplicação |
| --- | --- | --- |
| Produção | Python | Processamento de planilhas, validações, cruzamentos e composição das saídas |
| Produção | SQLite | Histórico de observações e trilha de auditoria |
| Produção | Outlook clássico e pywin32 | Preparação e envio controlado de notificações |
| Produção | HTML e XLSX | Resumo da cobrança e relação detalhada dos itens |
| DEV | Power BI | Projeção analítica para acompanhamento de pendências |
| Demonstração | Python, CSV e HTML | Triagem de dados sintéticos e prévia local sem dependências externas |

## Implementação demonstrativa

A amostra usa três CSVs e aceita um vínculo único por item depois de consolidar duplicatas idênticas. Vínculos distintos para o mesmo item ficam em revisão. O saldo usa as quantidades do item e do vínculo, sem somar duplicatas. A execução é local e não conecta sistemas nem envia mensagens.

Com Python 3.10 ou superior, na raiz do repositório:

```sh
python receipt_followup.py exemplos previa.html
python -m unittest discover -s tests -v
```

Abra o [HTML de exemplo](exemplos/cobranca.html) para conferir a evidência visual gerada pelo script abaixo.

Os comandos anteriores executam ou testam a amostra simplificada. A evidência visual completa usa dados sintéticos próprios. Para regenerar o HTML da imagem, execute na raiz do repositório:

```sh
python evidencia_email.py
```

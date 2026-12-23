# Download de XML de NF-e em lote

Script em Python que lê chaves de acesso de um arquivo CSV e baixa o XML de cada nota pela API v2 do [Meu Danfe](https://meudanfe.com.br/).

## Requisitos

- Python 3
- Api-Key criada na [Área do Cliente](https://web.meudanfe.com.br/), no menu API / Integração
- Saldo na conta: R$ 0,03 por chave buscada (notas que já estão na conta não são cobradas)

```bash
pip install requests pandas openpyxl pyxlsb
```

## Estrutura

```
Download-NotaFiscal-API/
├── main.py
├── excel/
│   └── dados.csv      # entrada
├── xml/               # XMLs baixados (criada pelo script)
└── erros.csv          # falhas da última execução
```

O CSV precisa do cabeçalho `CHAVES`, com uma chave de 44 dígitos por linha. Cuidado: salvar o CSV pelo Excel pode converter as chaves em notação científica e perder dígitos.

## Como executar

Na pasta do projeto, pelo PowerShell:

```powershell
$env:MEUDANFE_API_KEY="sua-chave-aqui"
python main.py
```

No Linux ou macOS, use `export` para definir a variável.

## Configurações (no início do `main.py`)

| Constante | Função |
|---|---|
| `PLANILHA` | Caminho do arquivo de entrada |
| `COLUNA` | Nome da coluna das chaves |
| `PASTA_XML` | Pasta de destino |
| `LIMITE` | Quantidade por execução. `10` para testar, `None` para todas |
| `INTERVALO` | Pausa entre chaves, em segundos |
| `MAX_TENTATIVAS` | Consultas de status por chave antes de desistir |

## Retomada e erros

Chaves que já têm um `.xml` em `PASTA_XML` são puladas. As falhas ficam em `erros.csv`, reescrito a cada execução. O script para nos erros HTTP 401, 402, 403 e 429 (autenticação, pagamento, permissão ou excesso de requisições).

Evite rodar várias vezes seguidas com chaves que falham: a API pode bloquear o IP e a conta.

## Segurança

Não publique a Api-Key, as chaves de acesso nem os XMLs, que contêm dados das notas. Sugestão de `.gitignore`:

```
excel/
xml/
erros.csv
.env
```
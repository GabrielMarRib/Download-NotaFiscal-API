"""Baixa XMLs de NF-e pela API v2 do Meu Danfe.

Instalar:  pip install requests pandas openpyxl pyxlsb
"""
import csv
import os
import sys
import time
from pathlib import Path
import re

import pandas as pd
import requests

PLANILHA = Path("excel/chaves_de_acesso_NFE.csv")
# PLANILHA = Path("excel/dados.csv")
COLUNA = "CHAVES"
PASTA_XML = Path("xml")
ARQUIVO_ERROS = Path("erros.csv")
LIMITE = None            # teste; troque para None para baixar tudo
INTERVALO = 0.5        # segundos entre chaves (2 por segundo)
MAX_TENTATIVAS = 10
BASE = "https://api.meudanfe.com.br/v2"


class ErroFatal(Exception):
    """Problema que afeta todas as chaves: melhor parar."""


def ler_chaves():
    linhas = PLANILHA.read_text(encoding="utf-8-sig").splitlines()
    chaves = [re.sub(r"\D", "", l) for l in linhas]
    return list(dict.fromkeys(c for c in chaves if c))


def chamar(sessao, metodo, caminho):
    resposta = sessao.request(metodo, f"{BASE}{caminho}", timeout=30)
    if resposta.status_code in (401, 402, 403, 429):
        raise ErroFatal(f"HTTP {resposta.status_code}: {resposta.text[:200]}")
    resposta.raise_for_status()
    return resposta


def baixar(sessao, chave):
    for _ in range(MAX_TENTATIVAS):
        status = chamar(sessao, "PUT", f"/fd/add/{chave}").json().get("status")
        if status == "OK":
            break
        if status not in ("WAITING", "SEARCHING"):
            raise ValueError(f"status {status}")
        time.sleep(1.5)
    else:
        raise ValueError("tempo esgotado")

    resposta = chamar(sessao, "GET", f"/fd/get/xml/{chave}")
    if resposta.text.lstrip().startswith("<"):
        xml = resposta.text
    else:
        xml = resposta.json().get("data", "")
    if not xml.lstrip().startswith("<"):
        raise ValueError("resposta sem XML: " + resposta.text[:200])
    return xml


def main():
    api_key = os.environ.get("MEUDANFE_API_KEY")
    if not api_key:
        sys.exit("Defina a variável de ambiente MEUDANFE_API_KEY.")

    PASTA_XML.mkdir(exist_ok=True)
    chaves = ler_chaves()
    pendentes = [c for c in chaves if not (PASTA_XML / f"{c}.xml").exists()]
    if LIMITE:
        pendentes = pendentes[:LIMITE]
    print(f"{len(chaves)} chaves na planilha, {len(pendentes)} nesta rodada.")

    sessao = requests.Session()
    sessao.headers["Api-Key"] = api_key
    erros = []
    try:
        for i, chave in enumerate(pendentes, 1):
            try:
                if len(chave) != 44 or not chave.isdigit():
                    raise ValueError("chave inválida (precisa ter 44 dígitos)")
                xml = baixar(sessao, chave)
                (PASTA_XML / f"{chave}.xml").write_text(xml, encoding="utf-8")
                print(f"[{i}/{len(pendentes)}] OK {chave}")
            except (ValueError, requests.RequestException) as erro:
                erros.append((chave, str(erro)))
                print(f"[{i}/{len(pendentes)}] ERRO {chave}: {erro}")
            time.sleep(INTERVALO)
    except ErroFatal as erro:
        print(f"Parando: {erro}")
    finally:
        with ARQUIVO_ERROS.open("w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f, delimiter=";")
            escritor.writerow(["chave", "erro"])
            escritor.writerows(erros)
        print(f"Fim. {len(erros)} erro(s), ver {ARQUIVO_ERROS}.")


if __name__ == "__main__":
    main()

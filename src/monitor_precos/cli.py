"""Linha de comando: cadastrar produtos, rodar a coleta e ver o histórico."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from .banco import Banco
from .fontes import fonte_arquivo
from .monitor import rodar


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="monitor-precos")
    p.add_argument("--banco", default="precos.db", help="arquivo SQLite")
    sub = p.add_subparsers(dest="comando", required=True)

    add = sub.add_parser("cadastrar", help="adiciona um produto a acompanhar")
    add.add_argument("nome")
    add.add_argument("url")
    add.add_argument("--alvo", type=float, required=True, help="preço que dispara o aviso")

    run = sub.add_parser("coletar", help="busca os preços agora")
    run.add_argument("--fonte", required=True, help="JSON com {url: preco}")

    sub.add_parser("listar", help="mostra os produtos e o último preço")

    args = p.parse_args(argv)
    banco = Banco(args.banco)
    try:
        if args.comando == "cadastrar":
            prod = banco.cadastrar(args.nome, args.url, args.alvo)
            print(f"Cadastrado #{prod.id}: {prod.nome} (alvo R$ {prod.preco_alvo:.2f})")
        elif args.comando == "coletar":
            alertas, erros = rodar(banco, fonte_arquivo(args.fonte), datetime.now())
            for a in alertas:
                print(
                    f"ALERTA {a.produto.nome}: R$ {a.preco:.2f} (economia de R$ {a.economia:.2f})"
                )
            for e in erros:
                print(f"ERRO {e}", file=sys.stderr)
            print(f"{len(banco.produtos())} produto(s) verificado(s), {len(alertas)} alerta(s).")
        elif args.comando == "listar":
            for prod in banco.produtos():
                ultimo = banco.ultimo_preco(prod.id)
                txt = "sem coleta" if ultimo is None else f"R$ {ultimo:.2f}"
                print(f"#{prod.id} {prod.nome}: alvo R$ {prod.preco_alvo:.2f}, último {txt}")
    finally:
        banco.fechar()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Fontes de preço. A fonte de exemplo lê um arquivo local, para o projeto rodar sem internet.

Para monitorar uma loja real, implemente outra função com a mesma assinatura e confira
antes os termos de uso e o robots.txt do site.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

Fonte = Callable[[str], float]


def fonte_arquivo(caminho: str | Path) -> Fonte:
    """Devolve uma fonte que busca o preço de cada URL num JSON do tipo {url: preco}."""
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))

    def buscar(url: str) -> float:
        if url not in dados:
            raise KeyError(f"Sem preço para {url}")
        return float(dados[url])

    return buscar

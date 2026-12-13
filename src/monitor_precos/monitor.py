"""Regra do monitor: coleta preços, grava o histórico e separa os alertas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .banco import Banco, Produto
from .fontes import Fonte


@dataclass(frozen=True)
class Alerta:
    produto: Produto
    preco: float

    @property
    def economia(self) -> float:
        return self.produto.preco_alvo - self.preco


def rodar(banco: Banco, fonte: Fonte, quando: datetime) -> tuple[list[Alerta], list[str]]:
    """Coleta o preço de cada produto. Devolve (alertas, erros)."""
    alertas: list[Alerta] = []
    erros: list[str] = []
    for produto in banco.produtos():
        try:
            preco = fonte(produto.url)
        except Exception as exc:  # noqa: BLE001 - uma falha não pode parar os outros produtos
            erros.append(f"{produto.nome}: {exc}")
            continue
        banco.registrar_preco(produto.id, preco, quando)
        if preco <= produto.preco_alvo:
            alertas.append(Alerta(produto, preco))
    return alertas, erros

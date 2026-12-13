"""Histórico de preços em SQLite (biblioteca padrão, sem dependências)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Produto:
    id: int
    nome: str
    url: str
    preco_alvo: float


SCHEMA = """
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    preco_alvo REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS precos (
    produto_id INTEGER NOT NULL REFERENCES produtos(id),
    coletado_em TEXT NOT NULL,
    preco REAL NOT NULL
);
"""


class Banco:
    def __init__(self, caminho: str = ":memory:") -> None:
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(SCHEMA)

    def fechar(self) -> None:
        self.con.close()

    def cadastrar(self, nome: str, url: str, preco_alvo: float) -> Produto:
        cur = self.con.execute(
            "INSERT INTO produtos (nome, url, preco_alvo) VALUES (?, ?, ?)",
            (nome, url, preco_alvo),
        )
        self.con.commit()
        return Produto(cur.lastrowid, nome, url, preco_alvo)

    def produtos(self) -> list[Produto]:
        rows = self.con.execute("SELECT * FROM produtos ORDER BY id").fetchall()
        return [Produto(r["id"], r["nome"], r["url"], r["preco_alvo"]) for r in rows]

    def registrar_preco(self, produto_id: int, preco: float, quando: datetime) -> None:
        self.con.execute(
            "INSERT INTO precos (produto_id, coletado_em, preco) VALUES (?, ?, ?)",
            (produto_id, quando.isoformat(timespec="minutes"), preco),
        )
        self.con.commit()

    def historico(self, produto_id: int) -> list[tuple[str, float]]:
        rows = self.con.execute(
            "SELECT coletado_em, preco FROM precos WHERE produto_id = ? ORDER BY coletado_em",
            (produto_id,),
        ).fetchall()
        return [(r["coletado_em"], r["preco"]) for r in rows]

    def ultimo_preco(self, produto_id: int) -> float | None:
        row = self.con.execute(
            "SELECT preco FROM precos WHERE produto_id = ? ORDER BY coletado_em DESC LIMIT 1",
            (produto_id,),
        ).fetchone()
        return None if row is None else row["preco"]

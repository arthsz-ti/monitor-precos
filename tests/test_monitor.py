from datetime import datetime

import pytest

from monitor_precos.banco import Banco
from monitor_precos.fontes import fonte_arquivo
from monitor_precos.monitor import rodar

AGORA = datetime(2026, 12, 13, 9, 0)


def test_alerta_quando_preco_cai_ao_alvo_ou_abaixo():
    banco = Banco()
    p = banco.cadastrar("Fone", "u1", 150.0)
    alertas, erros = rodar(banco, lambda url: 149.0, AGORA)
    assert erros == []
    assert len(alertas) == 1
    assert alertas[0].produto.id == p.id
    assert alertas[0].economia == pytest.approx(1.0)


def test_sem_alerta_quando_preco_acima_do_alvo():
    banco = Banco()
    banco.cadastrar("Fone", "u1", 150.0)
    alertas, _ = rodar(banco, lambda url: 159.9, AGORA)
    assert alertas == []


def test_historico_guarda_cada_coleta():
    banco = Banco()
    p = banco.cadastrar("Fone", "u1", 150.0)
    rodar(banco, lambda url: 170.0, datetime(2026, 12, 13, 9))
    rodar(banco, lambda url: 160.0, datetime(2026, 12, 14, 9))
    assert [preco for _, preco in banco.historico(p.id)] == [170.0, 160.0]
    assert banco.ultimo_preco(p.id) == 160.0


def test_falha_em_um_produto_nao_para_os_outros():
    banco = Banco()
    banco.cadastrar("Quebrado", "ruim", 10.0)
    banco.cadastrar("Ok", "bom", 10.0)

    def fonte(url):
        if url == "ruim":
            raise ValueError("página fora do ar")
        return 9.0

    alertas, erros = rodar(banco, fonte, AGORA)
    assert len(erros) == 1 and "Quebrado" in erros[0]
    assert [a.produto.nome for a in alertas] == ["Ok"]


def test_fonte_arquivo_le_json(tmp_path):
    arq = tmp_path / "precos.json"
    arq.write_text('{"u1": 12.5}', encoding="utf-8")
    assert fonte_arquivo(arq)("u1") == 12.5
    with pytest.raises(KeyError):
        fonte_arquivo(arq)("outra")

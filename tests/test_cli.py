from monitor_precos.cli import main


def test_fluxo_completo(tmp_path, capsys):
    banco = str(tmp_path / "p.db")
    fonte = tmp_path / "precos.json"
    fonte.write_text('{"https://x/fone": 140.0}', encoding="utf-8")

    assert main(["--banco", banco, "cadastrar", "Fone", "https://x/fone", "--alvo", "150"]) == 0
    assert main(["--banco", banco, "coletar", "--fonte", str(fonte)]) == 0
    saida = capsys.readouterr().out
    assert "ALERTA Fone" in saida
    assert main(["--banco", banco, "listar"]) == 0
    assert "último R$ 140.00" in capsys.readouterr().out

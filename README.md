# monitor-precos

Acompanha o preço de produtos ao longo do tempo, guarda o histórico e avisa quando o preço cai abaixo do valor que você definiu.

> Projeto de portfólio com **dados fictícios**. Os links usam o domínio `loja-exemplo.test`, que não existe.

## Problema

Quem quer comprar algo com desconto perde tempo abrindo o mesmo site todo dia, ou compra no pico porque não viu a queda. Um monitor simples resolve isso: você diz o preço que aceita, e ele avisa quando aparece.

## O que faz (escopo desta versão)

- Cadastra produtos com nome, URL e preço alvo.
- Coleta o preço de cada produto e grava cada leitura num histórico (SQLite, sem dependências externas).
- Gera alerta quando o preço fica igual ou abaixo do alvo, com o valor da economia.
- Se um produto falhar, os outros continuam sendo verificados.
- Linha de comando com três comandos: `cadastrar`, `coletar` e `listar`.

## Fora do escopo (por enquanto)

- Ler preços de sites reais. A fonte incluída lê um JSON local, para o projeto rodar sem depender de internet. Para uma loja de verdade, é preciso escrever uma fonte própria e checar antes os termos de uso e o `robots.txt` do site.
- Envio de alertas por WhatsApp, e-mail ou Slack. A saída inicial é o terminal; o canal de envio é o próximo passo.
- Agendamento. Hoje a coleta roda quando você chama o comando; para automatizar, basta um cron ou um workflow do GitHub Actions.
- Interface web.

## Como rodar

```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

monitor-precos cadastrar "Fone Bluetooth" https://loja-exemplo.test/produto/fone-bluetooth --alvo 150
monitor-precos coletar --fonte exemplos/precos.json
monitor-precos listar
```

Saída esperada do `coletar` com o exemplo incluído:

```
ALERTA Fone Bluetooth: R$ 140.00 (economia de R$ 10.00)
```

## Decisões de projeto

- **SQLite e não um servidor de banco:** o histórico é pequeno e o projeto fica fácil de rodar.
- **Fonte como função:** `Fonte` é só `url -> preço`. Trocar a fonte de exemplo por uma real não mexe na regra de alerta, que é testada separadamente.
- **Falha isolada:** um erro de coleta vira mensagem, não derruba a execução inteira.

## Testes

```bash
pytest
ruff check . && ruff format --check .
```

Os testes cobrem o disparo do alerta (no alvo, acima e abaixo), o histórico, a falha isolada de um produto e o fluxo completo da linha de comando.

## Próximos passos

1. Enviar o alerta por um canal (Telegram ou e-mail são os mais simples).
2. Agendar a coleta com GitHub Actions.
3. Escrever uma fonte real para uma loja, respeitando os termos.

## Licença

MIT.

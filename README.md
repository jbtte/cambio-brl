# cambio-brl

Monitora o câmbio de qualquer moeda para BRL via [AwesomeAPI](https://docs.awesomeapi.com.br/) e envia uma notificação quando o valor cair abaixo de um threshold configurável.

## Pré-requisitos

- Python 3.9+
- Raspberry Pi (ou qualquer Linux com cron)
- Token da notify-api

## Instalação no Raspberry Pi

```bash
# 1. Clone o repositório
cd ~
git clone https://github.com/seu-usuario/cambio-brl.git
cd cambio-brl

# 2. Crie e ative um virtualenv
python3 -m venv venv
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure o .env
cp .env.example .env
nano .env
```

## Configuração do .env

| Variável | Descrição | Exemplo |
|---|---|---|
| `NOTIFY_TOKEN` | Token de autenticação da notify-api | `abc123...` |
| `CURRENCY_PAIR` | Par de moedas no formato `FROM-TO` | `JPY-BRL` |
| `THRESHOLD` | Valor em BRL abaixo do qual notifica | `0.0370` |

Exemplos de pares suportados: `JPY-BRL`, `USD-BRL`, `EUR-BRL`, `GBP-BRL`.

## Teste manual

```bash
source venv/bin/activate
python cambio.py
```

O log também é gravado em `cambio.log` no mesmo diretório.

## Configurando o cron

```bash
crontab -e
```

Adicione uma das linhas abaixo (ajuste o caminho conforme necessário):

```cron
# A cada hora, das 8h às 22h (horário de Brasília)
0 8-22 * * * /home/pi/cambio-brl/venv/bin/python /home/pi/cambio-brl/cambio.py

# A cada 30 minutos
*/30 * * * * /home/pi/cambio-brl/venv/bin/python /home/pi/cambio-brl/cambio.py

# Uma vez por dia às 9h
0 9 * * * /home/pi/cambio-brl/venv/bin/python /home/pi/cambio-brl/cambio.py
```

> **Dica:** use o caminho absoluto do Python do venv para não depender do ambiente do shell no cron.

### Verificar se o cron está rodando

```bash
# Ver logs do cron (Raspberry Pi OS)
grep CRON /var/log/syslog | tail -20

# Ver o log do script
tail -f /home/pi/cambio-brl/cambio.log
```

### Fuso horário

O cron usa o fuso do sistema. Para confirmar ou alterar:

```bash
# Ver fuso atual
timedatectl

# Alterar para horário de Brasília
sudo timedatectl set-timezone America/Sao_Paulo
```

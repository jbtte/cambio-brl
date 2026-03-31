import os
import sys
import requests
import logging
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

NOTIFY_TOKEN = os.getenv("NOTIFY_TOKEN")
THRESHOLD = float(os.getenv("THRESHOLD", "0.04"))
CURRENCY_PAIR = os.getenv("CURRENCY_PAIR", "JPY-BRL").upper()  # ex: JPY-BRL, USD-BRL, EUR-BRL
NOTIFY_URL = "https://notify-api-production.up.railway.app/send"

_from, _to = CURRENCY_PAIR.split("-")
AWESOMEAPI_URL = f"https://economia.awesomeapi.com.br/json/last/{CURRENCY_PAIR}"
API_KEY = f"{_from}{_to}"  # chave no JSON da AwesomeAPI, ex: JPYBRL

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(os.path.dirname(__file__), "cambio.log")),
    ],
)


def fetch_rate() -> float:
    response = requests.get(AWESOMEAPI_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    return float(data[API_KEY]["bid"])


def send_notification(rate: float) -> None:
    if not NOTIFY_TOKEN:
        logging.error("NOTIFY_TOKEN não configurado no .env")
        sys.exit(1)

    message = (
        f"{CURRENCY_PAIR} abaixo do threshold!\n"
        f"Valor atual: R$ {rate:.4f}\n"
        f"Threshold: R$ {THRESHOLD:.4f}\n"
        f"Horário: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )

    headers = {"Authorization": f"Bearer {NOTIFY_TOKEN}"}
    payload = {
        "project": "💴 Câmbio",
        "message": message,
    }

    response = requests.post(NOTIFY_URL, json=payload, headers=headers, timeout=10)
    response.raise_for_status()
    logging.info("Notificação enviada com sucesso.")


FLAG_FILE = os.path.join(os.path.dirname(__file__), "notified.flag")


def main() -> None:
    logging.info(f"Verificando câmbio {CURRENCY_PAIR}...")

    rate = fetch_rate()
    logging.info(f"{CURRENCY_PAIR} atual: R$ {rate:.4f} | Threshold: R$ {THRESHOLD:.4f}")

    if rate < THRESHOLD:
        if os.path.exists(FLAG_FILE):
            logging.info("Abaixo do threshold, mas notificação já enviada — aguardando recuperação.")
        else:
            logging.info("Abaixo do threshold — enviando notificação.")
            send_notification(rate)
            open(FLAG_FILE, "w").close()
    else:
        if os.path.exists(FLAG_FILE):
            logging.info("Câmbio recuperou acima do threshold — resetando flag.")
            os.remove(FLAG_FILE)
        else:
            logging.info("Acima do threshold — nenhuma ação.")


if __name__ == "__main__":
    main()

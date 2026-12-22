
import base64
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import httpx
from dotenv import load_dotenv


load_dotenv()

MPESA_ENVIRONMENT = os.getenv("MPESA_ENVIRONMENT", "sandbox").lower()

if MPESA_ENVIRONMENT not in ("sandbox", "production"):
    raise RuntimeError("MPESA_ENVIRONMENT must be sandbox or production.")

MPESA_BASE_URL = (
    "https://sandbox.safaricom.co.ke"
    if MPESA_ENVIRONMENT == "sandbox"
    else "https://api.safaricom.co.ke"
)


def get_mpesa_config():
    config = {
        "consumer_key": os.getenv("MPESA_CONSUMER_KEY"),
        "consumer_secret": os.getenv("MPESA_CONSUMER_SECRET"),
        "shortcode": os.getenv("MPESA_BUSINESS_SHORTCODE"),
        "passkey": os.getenv("MPESA_PASSKEY"),
        "callback_url": os.getenv("MPESA_CALLBACK_URL"),
        "transaction_type": os.getenv(
            "MPESA_TRANSACTION_TYPE",
            "CustomerPayBillOnline"
        ),
    }

    missing = [
        name for name, value in config.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Missing M-Pesa configuration: " + ", ".join(missing)
        )

    if config["transaction_type"] not in (
        "CustomerPayBillOnline",
        "CustomerBuyGoodsOnline",
    ):
        raise RuntimeError("Invalid MPESA_TRANSACTION_TYPE.")

    if not config["callback_url"].startswith("https://"):
        raise RuntimeError("MPESA_CALLBACK_URL must use HTTPS.")

    return config


def get_mpesa_timestamp():
    # Safaricom timestamps use East Africa Time (UTC+3).
    eat = timezone(timedelta(hours=3))
    return datetime.now(eat).strftime("%Y%m%d%H%M%S")


def generate_mpesa_password(shortcode, passkey, timestamp):
    raw_password = f"{shortcode}{passkey}{timestamp}"
    return base64.b64encode(
        raw_password.encode("utf-8")
    ).decode("utf-8")


def get_mpesa_access_token():
    config = get_mpesa_config()

    url = (
        f"{MPESA_BASE_URL}"
        "/oauth/v1/generate?grant_type=client_credentials"
    )

    try:
        response = httpx.get(
            url,
            auth=(
                config["consumer_key"],
                config["consumer_secret"],
            ),
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

    except httpx.HTTPError as exc:
        if exc.response is not None:
            print("Daraja HTTP status:", exc.response.status_code)
            print("Daraja response:", exc.response.text[:500])

        raise RuntimeError(
            "Could not authenticate with Safaricom Daraja."
        ) from exc

    access_token = data.get("access_token")

    if not access_token:
        raise RuntimeError(
            "Safaricom did not return an access token."
        )

    return access_token

def initiate_stk_push(
    phone_number: str,
    amount: Decimal,
    order_id: int,
):
    config = get_mpesa_config()

    phone_number = (
        phone_number.strip()
        .replace(" ", "")
        .replace("-", "")
    )

    if phone_number.startswith("+"):
        phone_number = phone_number[1:]

    if phone_number.startswith("0") and len(phone_number) == 10:
        phone_number = "254" + phone_number[1:]

    if (
        len(phone_number) != 12
        or not phone_number.startswith("254")
        or not phone_number[3:].isdigit()
        or phone_number[3] not in ("1", "7")
    ):
        raise ValueError("Invalid Kenyan M-Pesa phone number.")

    amount = Decimal(str(amount))

    if amount < 1 or amount != amount.to_integral_value():
        raise ValueError(
            "M-Pesa payments must be at least KSh 1 "
            "and a whole number of shillings."
        )

    timestamp = get_mpesa_timestamp()

    password = generate_mpesa_password(
        config["shortcode"],
        config["passkey"],
        timestamp,
    )

    access_token = get_mpesa_access_token()

    payload = {
        "BusinessShortCode": config["shortcode"],
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": config["transaction_type"],
        "Amount": int(amount),
        "PartyA": phone_number,
        "PartyB": config["shortcode"],
        "PhoneNumber": phone_number,
        "CallBackURL": config["callback_url"],
        "AccountReference": f"PS{order_id}"[:12],
        "TransactionDesc": "Order payment",
    }

    try:
        response = httpx.post(
            f"{MPESA_BASE_URL}/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Safaricom could not process the STK Push request."
        ) from exc

    if data.get("ResponseCode") != "0":
        raise RuntimeError(
            data.get(
                "errorMessage",
                data.get(
                    "ResponseDescription",
                    "Safaricom rejected the STK Push request."
                )
            )
        )

    if not data.get("CheckoutRequestID"):
        raise RuntimeError(
            "Safaricom did not return a checkout request ID."
        )

    return data


def query_stk_push(checkout_request_id: str):
    config = get_mpesa_config()

    timestamp = get_mpesa_timestamp()

    password = generate_mpesa_password(
        config["shortcode"],
        config["passkey"],
        timestamp,
    )

    access_token = get_mpesa_access_token()

    payload = {
        "BusinessShortCode": config["shortcode"],
        "Password": password,
        "Timestamp": timestamp,
        "CheckoutRequestID": checkout_request_id,
    }

    try:
        response = httpx.post(
            f"{MPESA_BASE_URL}/mpesa/stkpushquery/v1/query",
            json=payload,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()

    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Could not query the M-Pesa transaction status."
        ) from exc

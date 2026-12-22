import requests
from django.conf import settings


def send_login_otp(phone_number):

    url = "https://control.msg91.com/api/v5/otp"

    params = {
        "template_id": settings.MSG91_TEMPLATE_ID,
        "mobile": "91" + phone_number,
        "otp_length": 6,
        "otp_expiry": 5,
    }

    headers = {
        "authkey": settings.MSG91_AUTH_KEY,
        "Content-Type": "application/json",
    }

    response = requests.post(
        url,
        params=params,
        json={},
        headers=headers,
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("type") != "success":
        raise ValueError("Unable to send OTP")

    return data

def verify_login_otp(phone_number, otp):

    url = "https://control.msg91.com/api/v5/otp/verify"

    params = {
        "mobile": "91" + phone_number,
        "otp": otp,
    }

    headers = {
        "authkey": settings.MSG91_AUTH_KEY,
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15,
    )

    response.raise_for_status()

    data = response.json()

    return data.get("type") == "success"
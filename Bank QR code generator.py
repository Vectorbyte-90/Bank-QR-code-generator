#!/usr/bin/env python3
"""
Bank Account QR Code Generator
-------------------------------
Generates a QR code image from bank account details as a JSON payload.

Usage:
    python generate_bank_qr.py

    You'll be prompted for each field. Press Enter to keep the default
    (shown in brackets) if you're generating the same account again.

Requirements:
    pip install qrcode[pil]
"""

import json
import qrcode
import os

# Edit these defaults to match your most commonly used account,
# so you can just hit Enter through the prompts next time.
DEFAULTS = {
    "accountNumber": "1234",
    "accountName": "abcd",
    "bankCode": "PCBLNPKA",
    "accountType": "CURRENT ACCOUNT NPR",
    "bankCodeCIPS": "2101",
}

# Order matters for consistent output; edit if your source format differs.
FIELD_ORDER = ["accountNumber", "accountName", "bankCode", "accountType", "bankCodeCIPS"]


def prompt_field(field_name, default_value):
    user_input = input(f"{field_name} [{default_value}]: ").strip()
    return user_input if user_input else default_value


def build_payload():
    data = {}
    for field in FIELD_ORDER:
        data[field] = prompt_field(field, DEFAULTS.get(field, ""))
    return data


def generate_qr(data, output_path):
    payload = json.dumps(data, separators=(",", ":"))

    qr = qrcode.QRCode(
        version=None,  # auto-size based on payload length
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)

    return payload, qr.version


def main():
    print("=== Bank Account QR Code Generator ===\n")
    data = build_payload()

    # Auto-name the output file based on account number, avoid overwriting
    default_filename = f"qr_{data.get('accountNumber', 'account')}.png"
    output_name = input(f"\nOutput filename [{default_filename}]: ").strip() or default_filename
    if not output_name.lower().endswith(".png"):
        output_name += ".png"

    output_path = os.path.join(os.getcwd(), output_name)

    payload, version = generate_qr(data, output_path)

    print("\n--- Done ---")
    print(f"Payload : {payload}")
    print(f"QR version used: {version}")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()

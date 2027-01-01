import io
import json

import qrcode
import streamlit as st


BANK_DIRECTORY = {
    "Prime Commercial Bank Ltd.": "PCBLNPKA",
}

DEFAULT_ACCOUNT = {
    "accountNumber": "1234",
    "accountName": "abcd",
    "accountType": "CURRENT ACCOUNT NPR",
}


def build_qr_image(data):
    payload = json.dumps(data, separators=(",", ":"))

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")
    image_buffer = io.BytesIO()
    image.save(image_buffer, format="PNG")
    image_buffer.seek(0)
    return image_buffer, payload, qr.version


st.set_page_config(page_title="Bank Account QR Generator", page_icon="📱", layout="wide")
st.title("Bank Account QR Code Generator")
st.caption("Generates a JSON-encoded QR code PNG from bank account details.")

bank_options = list(BANK_DIRECTORY) + ["Custom / Other"]
selected_bank = st.selectbox("Select Bank (auto-fills bankCode)", bank_options)
default_bank_code = BANK_DIRECTORY.get(selected_bank, "")

with st.form("qr_form"):
    col1, col2 = st.columns(2)
    with col1:
        account_number = st.text_input(
            "accountNumber", value=DEFAULT_ACCOUNT["accountNumber"]
        ).strip()
        account_name = st.text_input(
            "accountName", value=DEFAULT_ACCOUNT["accountName"]
        ).strip()
        account_type = st.text_input(
            "accountType", value=DEFAULT_ACCOUNT["accountType"]
        ).strip()
    with col2:
        bank_code = st.text_input("bankCode", value=default_bank_code).strip()
        filename = st.text_input(
            "Output filename",
            value=f"qr_{account_number or 'account'}.png",
        ).strip()

    submitted = st.form_submit_button("Generate QR Code")

if submitted:
    if not filename.lower().endswith(".png"):
        filename += ".png"

    account_data = {
        "accountNumber": account_number,
        "accountName": account_name,
        "bankCode": bank_code,
        "accountType": account_type,
    }
    image_buffer, payload, version = build_qr_image(account_data)

    st.image(image_buffer, caption=f"QR v{version}", width=300)
    st.code(payload, language="json")
    st.download_button(
        label="Download QR PNG",
        data=image_buffer.getvalue(),
        file_name=filename,
        mime="image/png",
    )

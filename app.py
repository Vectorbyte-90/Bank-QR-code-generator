import io
import json
import qrcode
import streamlit as st

DEFAULTS = {
    "accountNumber": "1234",
    "accountName": "abcd",
    "bankCode": "PCBLNPKA",
    "accountType": "CURRENT ACCOUNT NPR",
    "bankCodeCIPS": "2101",
}

FIELD_ORDER = [
    "accountNumber",
    "accountName",
    "bankCode",
    "accountType",
    "bankCodeCIPS",
]


def build_qr_image(data: dict):
    payload = json.dumps(data, separators=(",", ":"))

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf, payload, qr.version


st.set_page_config(page_title="Bank Account QR Generator", page_icon="📱")
st.title("Bank Account QR Code Generator")
st.caption("Generates a JSON-encoded QR code PNG from bank account fields.")

with st.form("qr_form"):
    values = {}
    for field in FIELD_ORDER:
        values[field] = st.text_input(field, value=DEFAULTS.get(field, "")).strip()

    filename = st.text_input(
        "Output filename",
        value=f"qr_{values['accountNumber'] or 'account'}.png",
    ).strip()
    submitted = st.form_submit_button("Generate QR Code")

if submitted:
    if not filename.lower().endswith(".png"):
        filename += ".png"

    png_buffer, payload, version = build_qr_image(values)

    st.image(png_buffer, caption=f"QR v{version}", width=300)
    st.code(payload, language="json")
    st.download_button(
        label="Download QR PNG",
        data=png_buffer.getvalue(),
        file_name=filename,
        mime="image/png",
    )

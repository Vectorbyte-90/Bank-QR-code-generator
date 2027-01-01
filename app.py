import io
import json
import pandas as pd
import qrcode
import streamlit as st

BANK_DIRECTORY = {
    "Prime Commercial Bank Ltd.": {
        "bankCode": "PCBLNPKA",
        "bankCodeCIPS": "2101",
    },
    # Add remaining NCHL member banks as needed:
    # "Nabil Bank Ltd.": {"bankCode": "NARBNPKA", "bankCodeCIPS": ""},
}

DEFAULT_ACCOUNT = {
    "accountNumber": "1234",
    "accountName": "abcd",
    "accountType": "CURRENT ACCOUNT NPR",
}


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


st.set_page_config(page_title="Bank Account QR Generator", page_icon="📱", layout="wide")
st.title("Bank Account QR Code Generator")
st.caption("Generates a JSON-encoded QR code PNG from bank account details.")

# --- Home Page: CIPS Code Reference ---
with st.expander("Bank CIPS Code Reference (Home Page Directory)", expanded=True):
    search_query = st.text_input(
        "Filter banks by name or code",
        placeholder="e.g. Prime or 2101",
    ).strip().lower()
    rows = [
        {
            "Bank": name,
            "SWIFT / Bank Code": meta["bankCode"],
            "CIPS Code": meta["bankCodeCIPS"],
        }
        for name, meta in BANK_DIRECTORY.items()
        if not search_query
        or search_query in name.lower()
        or search_query in meta["bankCode"].lower()
        or search_query in meta["bankCodeCIPS"].lower()
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# --- Generator Form ---
bank_options = list(BANK_DIRECTORY.keys()) + ["Custom / Other"]
selected_bank = st.selectbox("Select Bank (auto-fills bankCode & CIPS)", bank_options, index=0)

preset = BANK_DIRECTORY.get(selected_bank, {"bankCode": "", "bankCodeCIPS": ""})

with st.form("qr_form"):
    col1, col2 = st.columns(2)
    with col1:
        account_number = st.text_input("accountNumber", value=DEFAULT_ACCOUNT["accountNumber"]).strip()
        account_name = st.text_input("accountName", value=DEFAULT_ACCOUNT["accountName"]).strip()
        account_type = st.text_input("accountType", value=DEFAULT_ACCOUNT["accountType"]).strip()
    with col2:
        bank_code = st.text_input("bankCode", value=preset["bankCode"]).strip()
        filename = st.text_input(
            "Output filename",
            value=f"qr_{account_number or 'account'}.png",
        ).strip()

    submitted = st.form_submit_button("Generate QR Code")

if submitted:
    if not filename.lower().endswith(".png"):
        filename += ".png"

    data = {
        "accountNumber": account_number,
        "accountName": account_name,
        "bankCode": bank_code,
        "accountType": account_type,
        "bankCodeCIPS": preset["bankCodeCIPS"],
    }

    png_buffer, payload, version = build_qr_image(data)

    st.image(png_buffer, caption=f"QR v{version}", width=300)
    st.code(payload, language="json")
    st.download_button(
        label="Download QR PNG",
        data=png_buffer.getvalue(),
        file_name=filename,
        mime="image/png",
    )

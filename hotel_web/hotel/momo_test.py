# momo_test.py
import uuid
import json
import hmac
import hashlib
import requests

PARTNER_CODE = "MOMO"
ACCESS_KEY = "F8BBA842ECF85"
SECRET_KEY = "K951B6PE1waDMi640xX08PD3vg6EkVlz"
RETURN_URL = "http://127.0.0.1:8000/momo_return/"
IPN_URL = "http://127.0.0.1:8000/momo_ipn/"
ENDPOINT = "https://test-payment.momo.vn/v2/gateway/api/create"


def create_momo_payment(amount, order_info, order_id=None, extra_data=None):
    import uuid
    # orderId gửi MoMo = uuid, còn giữ lại ma_dat_phong trong extraData
    momo_order_id = str(uuid.uuid4())
    request_id = str(uuid.uuid4())
    request_type = "captureWallet"
    if extra_data:
        extra_data_str = json.dumps(extra_data, ensure_ascii=False)
    else:
        extra_data_str = ""
    raw_signature = (
        f"accessKey={ACCESS_KEY}"
        f"&amount={int(amount)}"
        f"&extraData={extra_data_str}"
        f"&ipnUrl={IPN_URL}"
        f"&orderId={momo_order_id}"
        f"&orderInfo={order_info}"
        f"&partnerCode={PARTNER_CODE}"
        f"&redirectUrl={RETURN_URL}"
        f"&requestId={request_id}"
        f"&requestType={request_type}"
    )

    signature = hmac.new(
        SECRET_KEY.encode("utf-8"),
        raw_signature.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    data = {
        "partnerCode": PARTNER_CODE,
        "accessKey": ACCESS_KEY,
        "requestId": request_id,
        "amount": str(int(amount)),
        "orderId": momo_order_id,  # gửi UUID cho MoMo
        "orderInfo": order_info,
        "redirectUrl": RETURN_URL,
        "ipnUrl": IPN_URL,
        "extraData": extra_data_str,  # giữ ma_dat_phong ở đây
        "requestType": request_type,
        "signature": signature,
        "lang": "vi"
    }

    response = requests.post(ENDPOINT, json=data)
    result = response.json()
    print("MoMo request:", data)
    print("MoMo result:", result)
    return result.get("payUrl")

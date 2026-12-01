"""Sample train ticket for Google Wallet -> an «Add to Google Wallet» link.

The ticket class and the ticket itself travel inside a signed JWT, so no other API call is needed:
whoever opens the link gets the ticket saved in Google Wallet on their phone.

Setup (once):
  1. Google Pay & Wallet Console -> https://pay.google.com/business/console
     open "Google Wallet API" and copy your Issuer ID.
  2. Google Cloud Console -> enable "Google Wallet API", create a Service Account and a JSON key.
  3. In the Wallet console: Users -> invite the service account e-mail as "Developer".

Run:
  python3 google_wallet_ticket.py --issuer 3388000000012345678 --key service-account.json \
      --name "Sara" --from "Station A" --to "Station B" --depart 2026-12-20T08:30 --arrive 2026-12-20T12:10

While the class is in review (demo mode) only the accounts listed as test users in the console can save it.
Only needs `cryptography` (pip install cryptography).
"""
import argparse, base64, json, time, uuid
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

LOGO = "https://storage.googleapis.com/wallet-lab-tools-codelab-artifacts-public/pass_google_logo.jpg"


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign_jwt(claims: dict, key: dict) -> str:
    head = {"alg": "RS256", "typ": "JWT", "kid": key["private_key_id"]}
    msg = b64(json.dumps(head, separators=(",", ":")).encode()) + "." + \
        b64(json.dumps(claims, separators=(",", ":"), ensure_ascii=False).encode())
    pk = serialization.load_pem_private_key(key["private_key"].encode(), password=None)
    return msg + "." + b64(pk.sign(msg.encode(), padding.PKCS1v15(), hashes.SHA256()))


def ticket(a) -> tuple[dict, dict]:
    class_id = f"{a.issuer}.{a.class_suffix}"
    number = a.ticket or uuid.uuid4().hex[:10].upper()
    cls = {
        "id": class_id,
        "issuerName": a.operator,
        "reviewStatus": "UNDER_REVIEW",
        "transitType": "RAIL",
        "logo": {"sourceUri": {"uri": a.logo}},
        "hexBackgroundColor": a.color,
        "multipleDevicesAndHoldersAllowedStatus": "ONE_USER_ALL_DEVICES",
    }
    obj = {
        "id": f"{a.issuer}.ticket-{number}",
        "classId": class_id,
        "state": "ACTIVE",
        "tripType": "ONE_WAY",
        "passengerType": "SINGLE_PASSENGER",
        "passengerNames": a.name,
        "ticketNumber": number,
        "hexBackgroundColor": a.color,
        "ticketLeg": {
            "originName": {"defaultValue": {"language": "en-US", "value": a.origin}},
            "destinationName": {"defaultValue": {"language": "en-US", "value": a.dest}},
            "departureDateTime": a.depart,
            "arrivalDateTime": a.arrive,
            "carriage": a.carriage,
            "ticketSeat": {"seatAssignment": {"defaultValue": {"language": "en-US", "value": a.seat}}},
            "fareName": {"defaultValue": {"language": "en-US", "value": a.fare}},
        },
        "barcode": {"type": "QR_CODE", "value": number, "alternateText": number},
    }
    return cls, obj


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--issuer", required=True, help="Issuer ID from the Google Pay & Wallet Console")
    p.add_argument("--key", required=True, help="service-account JSON key file")
    p.add_argument("--class-suffix", default="tolo_train_demo")
    p.add_argument("--operator", default="Tolo Travel Rail")
    p.add_argument("--logo", default=LOGO, help="public https URL of a square logo")
    p.add_argument("--color", default="#1f3a5f")
    p.add_argument("--name", default="Passenger")
    p.add_argument("--from", dest="origin", default="Station A")
    p.add_argument("--to", dest="dest", default="Station B")
    p.add_argument("--depart", default="2026-12-20T08:30")
    p.add_argument("--arrive", default="2026-12-20T12:10")
    p.add_argument("--carriage", default="4")
    p.add_argument("--seat", default="21A")
    p.add_argument("--fare", default="Second class")
    p.add_argument("--ticket", help="ticket number (random if omitted)")
    p.add_argument("--origin-site", action="append", default=[], help="site allowed to show the button")
    a = p.parse_args()

    key = json.load(open(a.key))
    cls, obj = ticket(a)
    claims = {
        "iss": key["client_email"],
        "aud": "google",
        "typ": "savetowallet",
        "iat": int(time.time()),
        "origins": a.origin_site,
        "payload": {"transitClasses": [cls], "transitObjects": [obj]},
    }
    print("https://pay.google.com/gp/v/save/" + sign_jwt(claims, key))


if __name__ == "__main__":
    main()

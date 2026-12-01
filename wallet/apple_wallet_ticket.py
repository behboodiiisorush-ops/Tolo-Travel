"""Sample train ticket for Apple Wallet -> a signed .pkpass file.

Open the .pkpass on an iPhone (Safari link, Mail, AirDrop, Messages) and it goes straight into Wallet.
To give it as a link, host the file and serve it with  Content-Type: application/vnd.apple.pkpass

Setup (once, needs an Apple Developer account, 99 USD/year):
  1. https://developer.apple.com/account/resources/identifiers/list/passTypeId
     -> "+" -> Pass Type IDs -> e.g. pass.com.yourname.train
  2. On that Pass Type ID -> Create Certificate (upload a CSR from Keychain Access), download the .cer,
     double-click it, then in Keychain Access export it with its private key as a .p12 file.
  3. Apple WWDR intermediate (G4): https://www.apple.com/certificateauthority/AppleWWDRCAG4.cer
  4. Your Team ID: https://developer.apple.com/account -> Membership details.

Run:
  python3 apple_wallet_ticket.py --p12 pass.p12 --p12-password "..." --wwdr AppleWWDRCAG4.cer \
      --team-id ABCDE12345 --pass-type-id pass.com.yourname.train \
      --name "Sara" --from "Station A" --to "Station B" --depart 2026-12-20T08:30 --arrive 2026-12-20T12:10
  -> ticket-XXXXXXXXXX.pkpass

Only needs `cryptography` and `Pillow`.
"""
import argparse, hashlib, io, json, os, uuid, zipfile
from datetime import datetime
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.serialization import pkcs7, pkcs12
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ICON = os.path.join(HERE, "..", "blender", "brand", "agetobudi_logo_round.png")


def load_cert(path):
    data = open(path, "rb").read()
    return x509.load_pem_x509_certificate(data) if b"-----BEGIN" in data else x509.load_der_x509_certificate(data)


def png(src, h, w=None):
    """Resize the image to height h (keeping aspect, max width w) and return PNG bytes."""
    im = Image.open(src).convert("RGBA")
    r = h / im.height
    if w and im.width * r > w:
        r = w / im.width
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def field(key, label, value):
    return {"key": key, "label": label, "value": value}


def pass_json(a, number):
    dep, arr = datetime.fromisoformat(a.depart), datetime.fromisoformat(a.arrive)
    hm = lambda d: d.strftime("%H:%M")
    return {
        "formatVersion": 1,
        "passTypeIdentifier": a.pass_type_id,
        "teamIdentifier": a.team_id,
        "serialNumber": number,
        "organizationName": a.operator,
        "description": f"{a.operator} train ticket",
        "logoText": a.operator,
        "foregroundColor": "rgb(255,255,255)",
        "labelColor": "rgb(190,210,235)",
        "backgroundColor": a.color,
        "relevantDate": dep.astimezone().isoformat(),
        "barcodes": [{"format": "PKBarcodeFormatQR", "message": number,
                      "messageEncoding": "iso-8859-1", "altText": number}],
        "boardingPass": {
            "transitType": "PKTransitTypeTrain",
            "headerFields": [field("date", "DATE", dep.strftime("%d %b"))],
            "primaryFields": [field("from", hm(dep), a.origin), field("to", hm(arr), a.dest)],
            "secondaryFields": [field("passenger", "PASSENGER", a.name),
                                field("fare", "CLASS", a.fare)],
            "auxiliaryFields": [field("carriage", "CARRIAGE", a.carriage),
                                field("seat", "SEAT", a.seat),
                                field("ticket", "TICKET", number)],
            "backFields": [field("info", "INFO", "Sample ticket made with apple_wallet_ticket.py.")],
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--p12", help="Pass Type ID certificate + private key exported from Keychain")
    p.add_argument("--p12-password", default=os.environ.get("PASS_P12_PASSWORD", ""))
    p.add_argument("--cert", help="instead of --p12: certificate (PEM/DER)")
    p.add_argument("--key", help="instead of --p12: private key (PEM)")
    p.add_argument("--wwdr", required=True, help="Apple WWDR G4 intermediate certificate")
    p.add_argument("--team-id", required=True)
    p.add_argument("--pass-type-id", required=True, help="e.g. pass.com.yourname.train")
    p.add_argument("--operator", default="Tolo Travel Rail")
    p.add_argument("--color", default="rgb(31,58,95)")
    p.add_argument("--icon", default=DEFAULT_ICON, help="square image for icon / logo")
    p.add_argument("--name", default="Passenger")
    p.add_argument("--from", dest="origin", default="Station A")
    p.add_argument("--to", dest="dest", default="Station B")
    p.add_argument("--depart", default="2026-12-20T08:30")
    p.add_argument("--arrive", default="2026-12-20T12:10")
    p.add_argument("--carriage", default="4")
    p.add_argument("--seat", default="21A")
    p.add_argument("--fare", default="Second class")
    p.add_argument("--ticket", help="ticket number (random if omitted)")
    p.add_argument("--out", help="output .pkpass (default ticket-<number>.pkpass)")
    a = p.parse_args()

    if a.p12:
        key, cert, _ = pkcs12.load_key_and_certificates(open(a.p12, "rb").read(), a.p12_password.encode() or None)
    else:
        cert = load_cert(a.cert)
        key = serialization.load_pem_private_key(open(a.key, "rb").read(), password=None)
    wwdr = load_cert(a.wwdr)

    number = a.ticket or uuid.uuid4().hex[:10].upper()
    files = {
        "pass.json": json.dumps(pass_json(a, number), ensure_ascii=False, indent=1).encode(),
        "icon.png": png(a.icon, 29), "icon@2x.png": png(a.icon, 58), "icon@3x.png": png(a.icon, 87),
        "logo.png": png(a.icon, 50, 160), "logo@2x.png": png(a.icon, 100, 320),
    }
    manifest = json.dumps({n: hashlib.sha1(b).hexdigest() for n, b in files.items()}).encode()
    signature = (pkcs7.PKCS7SignatureBuilder().set_data(manifest)
                 .add_signer(cert, key, hashes.SHA256()).add_certificate(wwdr)
                 .sign(serialization.Encoding.DER,
                       [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.Binary]))
    out = a.out or f"ticket-{number}.pkpass"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)
        z.writestr("manifest.json", manifest)
        z.writestr("signature", signature)
    print(out)


if __name__ == "__main__":
    main()

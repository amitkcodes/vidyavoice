#!/bin/bash
# Create a self-signed HTTPS certificate so phones can use the microphone (voice answers).
#   bash ~/vidyavoice_rpi/tools/make_cert.sh      then restart:  sudo systemctl restart vidyavoice
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/data/certs"
mkdir -p "$DIR"
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
  -keyout "$DIR/key.pem" -out "$DIR/cert.pem" \
  -subj "/CN=VidyaVoice" \
  -addext "subjectAltName=IP:10.42.0.1,IP:10.43.0.1,IP:127.0.0.1,DNS:localhost,DNS:vidyavoice.local" 2>/dev/null \
|| openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -keyout "$DIR/key.pem" -out "$DIR/cert.pem" -subj "/CN=10.42.0.1"
chmod 600 "$DIR/key.pem"
echo "✅ Certificate created in $DIR"
echo "   Voice URL for phones:  https://10.42.0.1:5443  (tap 'Advanced' → 'Proceed' once)"

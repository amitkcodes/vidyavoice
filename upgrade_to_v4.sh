#!/bin/bash
# ════════════════════════════════════════════════════════════
# Upgrade an existing VidyaVoice (v2/v3) Raspberry Pi to v4 — keeps all student data.
#   1) Copy the v4 files over your old folder (keep the old data/ folder!)
#   2) cd ~/vidyavoice_rpi && sudo bash upgrade_to_v4.sh
# Hotspot settings are NOT touched.
# ════════════════════════════════════════════════════════════
if [ "$EUID" -ne 0 ]; then echo "❌ Run with sudo:  sudo bash upgrade_to_v4.sh"; exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_USER="${SUDO_USER:-pi}"
echo "⬆️  Upgrading VidyaVoice to v4 in $SCRIPT_DIR"
systemctl stop vidyavoice 2>/dev/null || true

echo "📦 Optional packages (skipped if no internet)..."
apt-get install -y openssl fonts-noto-color-emoji -qq 2>/dev/null || true

echo "📚 Growing the question bank to ~12 lakh questions (only NEW questions are added)..."
echo "   ⏳ 10–20 minutes on Raspberry Pi 4 — please wait"
python3 "$SCRIPT_DIR/build_question_bank.py" --per-chapter "${VV_PER_CHAPTER:-20000}"

echo "🔐 HTTPS certificate for voice answers..."
[ -f "$SCRIPT_DIR/data/certs/cert.pem" ] || bash "$SCRIPT_DIR/tools/make_cert.sh"
chown -R "$RUN_USER:$RUN_USER" "$SCRIPT_DIR" 2>/dev/null || true

if [ ! -f /etc/systemd/system/vidyavoice.service ]; then
cat > /etc/systemd/system/vidyavoice.service << EOF
[Unit]
Description=VidyaVoice Offline Learning Server
After=network.target

[Service]
ExecStart=/usr/bin/python3 ${SCRIPT_DIR}/app.py
WorkingDirectory=${SCRIPT_DIR}
Restart=always
User=${RUN_USER}
Environment=PYTHONUNBUFFERED=1
Environment=VV_TEACHER_PIN=1234
LimitNOFILE=8192

[Install]
WantedBy=multi-user.target
EOF
fi
# older services: allow many phone connections
grep -q LimitNOFILE /etc/systemd/system/vidyavoice.service || \
  sed -i 's/^\[Service\]$/[Service]\nLimitNOFILE=8192/' /etc/systemd/system/vidyavoice.service
# ── Built-in WiFi allows only 7 phones in hotspot mode with the standard firmware.
#    The "minimal" firmware supports ~19 phones (drops roaming/DFS features we don't need).
if [ -f /lib/firmware/cypress/cyfmac43455-sdio-minimal.bin ] && command -v update-alternatives >/dev/null; then
  update-alternatives --set cyfmac43455-sdio.bin /lib/firmware/cypress/cyfmac43455-sdio-minimal.bin >/dev/null 2>&1 \
    && echo "   📶 WiFi firmware switched to 'minimal' → up to ~19 phones on the built-in hotspot (after reboot)" \
    || echo "   ℹ️  Could not switch WiFi firmware automatically — see README (max 7 phones until switched)"
fi
systemctl daemon-reload
systemctl enable vidyavoice
systemctl restart vidyavoice
sleep 3
python3 "$SCRIPT_DIR/tools/db_stats.py" || true
if curl -s -m 5 http://127.0.0.1:5000/api/health | grep -q '"ok"'; then
  echo "✅ VidyaVoice v4 is running!"
  echo "   Students:  http://10.42.0.1:5000      Voice: https://10.42.0.1:5443"
else
  echo "⚠️  Server did not answer yet. Check:  journalctl -u vidyavoice -n 40 --no-pager"
fi

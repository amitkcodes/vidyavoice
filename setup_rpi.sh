#!/bin/bash
# ════════════════════════════════════════════════════════════
# VidyaVoice RPi v4 — Setup Script (new UI + 12 lakh question bank + voice)
# Run ONCE on Raspberry Pi 4:   chmod +x setup_rpi.sh && sudo ./setup_rpi.sh
# Works on Raspberry Pi OS Bookworm (NetworkManager) and older Bullseye (dhcpcd)
# ════════════════════════════════════════════════════════════
set -e
if [ "$EUID" -ne 0 ]; then echo "❌ Please run with sudo:  sudo ./setup_rpi.sh"; exit 1; fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_USER="${SUDO_USER:-pi}"
SSID="${VV_SSID:-VidyaVoice-School}"
WIFI_PASS="${VV_WIFI_PASS:-vidyavoice123}"
echo "🎙️ VidyaVoice RPi v4 Setup Starting...  (folder: $SCRIPT_DIR, user: $RUN_USER)"

# ── 1. Packages ───────────────────────────────────────────
echo "📦 [1/5] Installing packages (internet needed only for this step)..."
apt-get update -qq
apt-get install -y python3-pip python3-flask sqlite3 openssl -qq
apt-get install -y fonts-noto-color-emoji -qq 2>/dev/null || true   # emoji on the Pi's own screen
apt-get install -y python3-waitress -qq 2>/dev/null || \
  pip3 install waitress --break-system-packages 2>/dev/null || pip3 install waitress 2>/dev/null || true

# ── 2. Question bank ──────────────────────────────────────
echo "📚 [2/5] Building offline Question Bank — about 12 lakh questions (Class 1–6, all subjects)"
echo "   ⏳ Takes about 10–20 minutes on Raspberry Pi 4. Please wait..."
mkdir -p "$SCRIPT_DIR/data"
python3 "$SCRIPT_DIR/build_question_bank.py" --per-chapter "${VV_PER_CHAPTER:-20000}"
# HTTPS certificate so phones can use the microphone (voice answers) on https://10.42.0.1:5443
sudo -u "$RUN_USER" bash "$SCRIPT_DIR/tools/make_cert.sh" || bash "$SCRIPT_DIR/tools/make_cert.sh" || true
chown -R "$RUN_USER:$RUN_USER" "$SCRIPT_DIR" 2>/dev/null || true

# ── 3. Auto-start service ─────────────────────────────────
echo "⚡ [3/5] Creating auto-start service..."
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
systemctl daemon-reload
systemctl enable vidyavoice
systemctl restart vidyavoice || true

# ── 4. WiFi hotspot ───────────────────────────────────────
echo "📡 [4/5] Setting up WiFi hotspot '$SSID'..."
if [ "${VV_SKIP_HOTSPOT:-0}" = "1" ]; then
  echo "   Skipped (VV_SKIP_HOTSPOT=1)."
elif systemctl is-active --quiet NetworkManager; then
  # Raspberry Pi OS Bookworm and newer
  systemctl disable --now hostapd dnsmasq 2>/dev/null || true
  rfkill unblock wifi 2>/dev/null || true
  nmcli con delete VidyaVoice >/dev/null 2>&1 || true
  nmcli con add type wifi ifname wlan0 con-name VidyaVoice autoconnect yes ssid "$SSID" \
    802-11-wireless.mode ap 802-11-wireless.band bg \
    ipv4.method shared ipv4.addresses 10.42.0.1/24 \
    wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$WIFI_PASS"
  nmcli con modify VidyaVoice connection.autoconnect-priority 100
  echo "   ✅ Hotspot created (NetworkManager). It starts after reboot."
  # ── Built-in WiFi allows only 7 phones in hotspot mode with the standard firmware.
  #    The "minimal" firmware supports ~19 phones (drops roaming/DFS features we don't need).
  if [ -f /lib/firmware/cypress/cyfmac43455-sdio-minimal.bin ] && command -v update-alternatives >/dev/null; then
    update-alternatives --set cyfmac43455-sdio.bin /lib/firmware/cypress/cyfmac43455-sdio-minimal.bin >/dev/null 2>&1 \
      && echo "   📶 WiFi firmware switched to 'minimal' → up to ~19 phones on the built-in hotspot (after reboot)" \
      || echo "   ℹ️  Could not switch WiFi firmware automatically — see README (max 7 phones until switched)"
  fi

else
  # Older Raspberry Pi OS (Bullseye) with dhcpcd
  apt-get install -y hostapd dnsmasq -qq
  systemctl unmask hostapd || true
  cat > /etc/hostapd/hostapd.conf << EOF
interface=wlan0
driver=nl80211
ssid=$SSID
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=$WIFI_PASS
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
EOF
  grep -q 'DAEMON_CONF="/etc/hostapd/hostapd.conf"' /etc/default/hostapd 2>/dev/null || \
    echo 'DAEMON_CONF="/etc/hostapd/hostapd.conf"' >> /etc/default/hostapd
  [ -f /etc/dnsmasq.conf.bak ] || mv /etc/dnsmasq.conf /etc/dnsmasq.conf.bak 2>/dev/null || true
  cat > /etc/dnsmasq.conf << 'EOF'
interface=wlan0
dhcp-range=10.42.0.10,10.42.0.200,255.255.255.0,24h
address=/vidyavoice.local/10.42.0.1
EOF
  grep -q "static ip_address=10.42.0.1/24" /etc/dhcpcd.conf || cat >> /etc/dhcpcd.conf << 'EOF'
interface wlan0
static ip_address=10.42.0.1/24
nohook wpa_supplicant
EOF
  systemctl enable hostapd || true
  systemctl enable dnsmasq || true
  echo "   ✅ Hotspot configured (hostapd + dnsmasq)."
fi

# ── 5. Done ───────────────────────────────────────────────
echo ""
echo "✅ [5/5] Setup Complete!"
python3 "$SCRIPT_DIR/tools/db_stats.py" || true
echo ""
echo "📡 WiFi Network: $SSID"
echo "🔑 Password:     $WIFI_PASS"
echo "🌐 Student URL:  http://10.42.0.1:5000"
echo "🎤 Voice URL:    https://10.42.0.1:5443   (first time: Advanced → Proceed)"
echo "👩‍🏫 Teacher PIN:  1234  (change VV_TEACHER_PIN in /etc/systemd/system/vidyavoice.service)"
echo ""
echo "⚠️  After reboot the Pi's WiFi becomes the hotspot (no internet on the Pi)."
echo "Reboot now:  sudo reboot"

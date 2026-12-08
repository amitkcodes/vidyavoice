#!/bin/bash
# ════════════════════════════════════════════════════════════
# Big class mode: use an ordinary WiFi router for 20–100+ phones.
# The Pi's built-in WiFi can serve only ~19 phones (7 with standard firmware).
#
#  1. Set the router to "Access Point mode" (router settings → Operation Mode → Access Point),
#     or simply turn OFF its DHCP server. Give it a WiFi name, e.g. VidyaVoice-Class.
#  2. Connect a LAN cable: Pi Ethernet port  →  router LAN port (NOT the WAN/Internet port).
#  3. On the Pi:   sudo bash ~/vidyavoice_rpi/tools/router_mode.sh
#  4. Phones join the router's WiFi and open  http://10.43.0.1:5000
#     (the Pi's own hotspot http://10.42.0.1:5000 keeps working too).
# Undo:  sudo nmcli con delete VidyaVoice-LAN
# ════════════════════════════════════════════════════════════
if [ "$EUID" -ne 0 ]; then echo "Run with sudo"; exit 1; fi
if ! systemctl is-active --quiet NetworkManager; then
  echo "❌ This helper needs Raspberry Pi OS Bookworm (NetworkManager)."; exit 1
fi
nmcli con delete VidyaVoice-LAN >/dev/null 2>&1 || true
nmcli con add type ethernet ifname eth0 con-name VidyaVoice-LAN autoconnect yes \
  ipv4.method shared ipv4.addresses 10.43.0.1/24 ipv6.method disabled
nmcli con modify VidyaVoice-LAN connection.autoconnect-priority 100
nmcli con up VidyaVoice-LAN && echo "✅ Router mode ON — phones on the router WiFi open:  http://10.43.0.1:5000"
echo "   🎤 Voice page: https://10.43.0.1:5443  (re-run tools/make_cert.sh once so the certificate includes this address)"

#!/bin/bash
# Re-create and start the VidyaVoice hotspot + restart the server.
#   sudo bash ~/vidyavoice_rpi/tools/fix_hotspot.sh
if [ "$EUID" -ne 0 ]; then echo "Run with sudo"; exit 1; fi
SSID="${VV_SSID:-VidyaVoice-School}"; PASS="${VV_WIFI_PASS:-vidyavoice123}"
if ! systemctl is-active --quiet NetworkManager; then
  echo "NetworkManager not running (old OS). Restarting hostapd/dnsmasq instead..."
  systemctl unmask hostapd 2>/dev/null; systemctl restart dhcpcd hostapd dnsmasq; systemctl restart vidyavoice; exit
fi
# old hostapd/dnsmasq from the first setup version conflict with NetworkManager
systemctl disable --now hostapd dnsmasq 2>/dev/null || true
rfkill unblock wifi 2>/dev/null || true
nmcli radio wifi on
nmcli con delete VidyaVoice >/dev/null 2>&1 || true
nmcli con add type wifi ifname wlan0 con-name VidyaVoice autoconnect yes ssid "$SSID" \
  802-11-wireless.mode ap 802-11-wireless.band bg \
  ipv4.method shared ipv4.addresses 10.42.0.1/24 \
  wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$PASS"
nmcli con modify VidyaVoice connection.autoconnect-priority 100
nmcli con up VidyaVoice && echo "✅ Hotspot '$SSID' is ON at 10.42.0.1"
systemctl restart vidyavoice && echo "✅ VidyaVoice server restarted"
sleep 2
curl -s -m 5 http://10.42.0.1:5000/api/health && echo && echo "✅ Open http://10.42.0.1:5000 on the phone"

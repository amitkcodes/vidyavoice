#!/bin/bash
# VidyaVoice — network & server checker.  Run on the Raspberry Pi:
#   bash ~/vidyavoice_rpi/tools/check_network.sh
G='\033[0;32m'; R='\033[0;31m'; Y='\033[1;33m'; N='\033[0m'
ok(){ echo -e "${G}✅ $1${N}"; }
bad(){ echo -e "${R}❌ $1${N}"; }
info(){ echo -e "${Y}👉 $1${N}"; }
PORT="${VV_PORT:-5000}"
echo "════════ VidyaVoice checker ════════"

echo; echo "1) Is this a Raspberry Pi?"
if grep -qi "raspberry" /proc/device-tree/model 2>/dev/null; then ok "$(tr -d '\0' </proc/device-tree/model)"
else bad "This is NOT a Raspberry Pi. Run app.py ON THE PI (via SSH / VS Code Remote-SSH), not on your laptop."; fi

echo; echo "2) WiFi hotspot (wlan0)"
WIP=$(ip -4 addr show wlan0 2>/dev/null | awk '/inet /{print $2}')
if [ -n "$WIP" ]; then echo "   wlan0 IP: $WIP"; else bad "wlan0 has no IP address"; fi
if [[ "$WIP" == 10.42.0.1/* ]]; then ok "Hotspot IP is 10.42.0.1"
else bad "wlan0 is not 10.42.0.1 → hotspot not active"; info "Fix: sudo bash ~/vidyavoice_rpi/tools/fix_hotspot.sh"; fi
if command -v nmcli >/dev/null; then
  nmcli -t -f NAME,TYPE,DEVICE con show --active | grep -q '^VidyaVoice:' && ok "NetworkManager hotspot 'VidyaVoice' is ACTIVE" \
    || bad "Hotspot connection 'VidyaVoice' is not active"
  iw dev wlan0 info 2>/dev/null | grep -q "type AP" && ok "wlan0 is in Access-Point mode" || bad "wlan0 is NOT in hotspot (AP) mode"
fi

echo; echo "3) VidyaVoice server"
if systemctl is-active --quiet vidyavoice; then ok "Service 'vidyavoice' is running"
else bad "Service 'vidyavoice' is NOT running"; info "Logs: journalctl -u vidyavoice -n 40 --no-pager"; fi
LISTEN=$(ss -ltnp 2>/dev/null | grep ":$PORT ")
if [ -z "$LISTEN" ]; then bad "Nothing is listening on port $PORT"
elif echo "$LISTEN" | grep -q "127.0.0.1:$PORT"; then bad "Server listens ONLY on 127.0.0.1 (phones cannot connect)"; info "Run with: python3 app.py   (NOT 'flask run')"
else ok "Listening on port $PORT for all devices"; fi

echo; echo "4) Test the web page from the Pi itself"
if curl -s -m 5 "http://127.0.0.1:$PORT/api/health" | grep -q '"ok"'; then ok "http://localhost:$PORT works"; else bad "localhost:$PORT does not answer"; fi
if curl -s -m 5 "http://10.42.0.1:$PORT/api/health" | grep -q '"ok"'; then ok "http://10.42.0.1:$PORT works"; else bad "10.42.0.1:$PORT does not answer"; fi

if curl -sk -m 5 "https://10.42.0.1:5443/api/health" | grep -q '"ok"'; then ok "🎤 Voice page https://10.42.0.1:5443 works"
else info "Voice (https) page not answering — run: bash ~/vidyavoice_rpi/tools/make_cert.sh && sudo systemctl restart vidyavoice"; fi

echo; echo "5) Firewall"
if command -v ufw >/dev/null && ufw status 2>/dev/null | grep -q "Status: active"; then
  bad "ufw firewall is active"; info "Fix: sudo ufw allow $PORT/tcp && sudo ufw allow 67/udp && sudo ufw allow 53"
else ok "No ufw firewall blocking"; fi

echo; echo "6) Question bank"
[ -f "$(dirname "$0")/../data/question_bank.db" ] && ok "question_bank.db exists" || bad "question_bank.db missing → python3 build_question_bank.py"

echo; echo "════════ On the PHONE ════════"
echo "   • Turn OFF mobile data   • If it says 'No internet', choose 'Stay connected / Keep WiFi'"
echo "   • Type exactly:  http://10.42.0.1:$PORT   (http, not https)"
echo "   • Quick test:    http://10.42.0.1:$PORT/api/health"

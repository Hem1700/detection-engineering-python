import ipaddress
import time

import requests

INTERNAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]


def is_internal(ip):
    address = ipaddress.ip_address(ip)
    return any(address in network for network in INTERNAL)


def lookup_ip(base_url, ip, token):
    if is_internal(ip):
        return {"verdict": "internal"}
    for attempt in range(2):
        if attempt > 0:
            time.sleep(0.1)
        try:
            response = requests.get(
                f"{base_url}/ip",
                params={"ip": ip},
                headers={"Authorization": f"Bearer {token}"},
                timeout=5,
            )
            if response.status_code == 200:
                return response.json()
        except (requests.RequestException, ValueError):  # ValueError: reply was not JSON
            continue
        if response.status_code != 429 and response.status_code < 500:
            break
    return {"verdict": "unknown"}


def escape_slack(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_message(alert, intel):
    return (f"[{alert['severity'].upper()}] {alert['rule']}: {escape_slack(alert['user'])} "
            f"from {alert['src_ip']} (intel: {intel.get('verdict', 'unknown')})")


def post_slack(webhook_url, text):
    try:
        response = requests.post(webhook_url, json={"text": text}, timeout=5)
    except requests.RequestException:
        return False
    return response.status_code == 200


def handle_alert(alert, base_url, token, webhook_url):
    intel = lookup_ip(base_url, alert["src_ip"], token)
    return post_slack(webhook_url, build_message(alert, intel))

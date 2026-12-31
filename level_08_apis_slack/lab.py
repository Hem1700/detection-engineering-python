# Lab 8: enrich an alert and post it to Slack. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import ipaddress
import time

import requests

INTERNAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]


def is_internal(ip):
    """Provided: True for a company-internal address."""
    address = ipaddress.ip_address(ip)
    return any(address in network for network in INTERNAL)


def lookup_ip(base_url, ip, token):
    """Return the intel for ip as a dict. Never raise because the API failed."""
    return None


def escape_slack(text):
    """Escape & < > for Slack. Replace & first."""
    return None


def build_message(alert, intel):
    """Return "[HIGH] brute_force: dana from 1.2.3.4 (intel: malicious)".
    Severity is upper case. Escape the user, because an attacker can choose it."""
    return None


def post_slack(webhook_url, text):
    """POST {"text": text} as JSON with a timeout. True on status 200, otherwise False.
    Return False on connection errors. Do not retry."""
    return None


def handle_alert(alert, base_url, token, webhook_url):
    """Look up alert["src_ip"], build the message, post it, return post_slack's result."""
    return None

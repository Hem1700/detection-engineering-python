def rule(user, src_ip, failed, succeeded, known_ip):
    failed = int(failed)
    is_approved_scanner = user == "svc_vulnscan" and src_ip == "10.0.5.20"
    is_alert = failed >= 10 and succeeded and not known_ip and not is_approved_scanner
    return is_alert

# Why check user AND IP for the scanner? Excluding the user alone would hide
# an attacker who stole the scanner's password (event 6).

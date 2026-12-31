# Lab 1: successful login after many failures (MITRE ATT&CK T1110, Brute Force)
# Edit only the lines marked TODO. The indentation (4 spaces) matters.


def rule(user, src_ip, failed, succeeded, known_ip):
    # TODO 1: failed arrives as text, such as "14". Convert it to a whole number.
    failed = int(failed)

    # TODO 2: True only for the approved scanner: user "svc_vulnscan" AND IP "10.0.5.20"
    if user == "svc_vulnscan" and src_ip == "10.0.5.20":
        is_approved_scanner = True
    else:
        is_approved_scanner = False

    # TODO 3: True when all four conditions in README.md are met
    if failed >= 10 and succeeded == True and known_ip == False and is_approved_scanner == False:
        is_alert = True
    else:
        is_alert = False

    return is_alert

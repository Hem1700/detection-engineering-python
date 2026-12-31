# Lesson 1 examples. Predict each line's output before you run this file.

host = "web-01"
port = 22
risk_score = 7.5
mfa_used = False

print(type(host), type(port), type(risk_score), type(mfa_used))

alerts_open = 10
alerts_open = alerts_open - 4
print(f"Open alerts: {alerts_open}")

is_risky = port == 22 and not mfa_used
print(f"{host} risky={is_risky}")

print("Host: {host}")   # no f before the quotes

print("4625" == 4625)
print(int("4625") == 4625)

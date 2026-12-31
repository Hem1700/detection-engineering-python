# Rapid fire: 30 questions

Answer each one out loud in 30 to 60 seconds. Aim for two to four sentences: the answer, why it matters for detection,
and one limit. The last ten may need 90 seconds and some arithmetic.

If you don't know, say so and explain how you'd find out. Then mark the question and come back to it.

Answers are in [../solutions/level_20_final_loop.md](../solutions/level_20_final_loop.md). Scoring is in
[scorecard.md](scorecard.md).

## Easier (1 to 10)

1. **Cloud:** What is the difference between CloudTrail management events and data events?
2. **Endpoint:** What do Windows Security events 4624, 4625 and 4688 record?
3. **Identity:** Which kinds of multi-factor authentication (MFA) resist phishing, and why?
4. **Statistics:** Define precision and recall. Which one do analysts feel every day?
5. **Cloud:** An access key ID starts with `ASIA` instead of `AKIA`. What does that tell you?
6. **Network:** What can VPC (virtual private cloud) flow logs tell you, and what can they not?
7. **Kubernetes:** What does the Kubernetes audit log record, and what does it miss?
8. **Detection engineering:** What do you gain by keeping detections as code?
9. **Endpoint:** In event 4624, what do logon types 2, 3 and 10 mean?
10. **Detection engineering:** Why send an alert twice rather than risk losing it, and how do you make that harmless?

## Medium (11 to 20)

11. **Cloud:** Which attack does IMDSv2, version 2 of the AWS instance metadata service, make harder?
12. **Identity:** What is the difference between an access token, a refresh token and an ID token?
13. **Endpoint:** An attacker clears the Windows Security log. What do you still see?
14. **Endpoint:** What does PowerShell event 4104 give you that event 4688 doesn't?
15. **Identity:** How does Kerberoasting work, and which event helps you find it?
16. **Kubernetes:** Which fields in a pod creation request suggest a container escape attempt?
17. **Network:** What is a TLS client fingerprint such as JA3 or JA4 good for, and how does it fail?
18. **Identity:** How does an adversary-in-the-middle phishing page get past push MFA, and what would you alert on?
19. **Detection engineering:** A rule has been silent for 90 days. How do you prove that it still works?
20. **AI security:** What is indirect prompt injection, and how can it reach an alert triage agent?

## Hard (21 to 30)

21. **Statistics:** 2,000,000 events a day, 20 of them malicious. A rule catches 95% of attacks and has a 0.1% false
    positive rate. What is its precision?
22. **Cloud:** A role trusts a CI (continuous integration) provider through OpenID Connect (OIDC). What mistake lets
    any repository on that provider assume it, and what would you see in CloudTrail?
23. **Endpoint and identity:** What is DCSync, and how do you detect it?
24. **Kubernetes:** Which role-based access control (RBAC) permissions let a user gain more power than they appear
    to have?
25. **Network and statistics:** Malware checks in every 60 seconds with random jitter spread evenly up to 50% either
    way. What is the coefficient of variation of the gaps? Will a limit of 0.1 catch it?
26. **Detection engineering:** You tuned a threshold on last month's logs and it gives perfect results on last month's
    logs. What is wrong?
27. **Statistics:** Two analysts each mark 90% of alerts benign, and they agree on 90% of alerts. Is that good
    agreement?
28. **AI security:** Which three abilities make an AI agent dangerous when it has all of them together?
29. **AI security:** Why is "auto-close when the model is at least 95% confident" not a safe rule?
30. **AI security and statistics:** A new model version has the same overall accuracy as the old one. How do you decide
    whether to release it?

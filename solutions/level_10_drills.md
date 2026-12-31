# Level 10 model answers

Thresholds are starting points. Always say you'd set them from a backtest on real data.

## Drill 1: password spray
- **Data:** identity provider sign-in logs: user, source IP, network owner (ASN), result, user agent.
- **Logic:** `WHERE result = fail GROUP BY src_ip, window 30m HAVING distinct(user) >= 15`.
  Raise severity if the same source also has a success.
- **False positives:** offices and VPNs that share an IP. Compare against that source's normal level
  and use the failure rate, rather than excluding the IP completely.
- **Testing:** 14 and 15 users, one user failing 100 times (must not fire), 30-day backtest.
- **Response / gaps:** check any account that succeeded first. Rotating IPs evade it, so also group by
  ASN or user agent and watch the company-wide failure rate.

## Drill 2: MFA fatigue
- **Data:** MFA logs: user, factor, result, time, IP of the sign-in attempt.
- **Logic:** 5 or more denied or timed-out pushes for one user in 10 minutes, then an approval.
  Also send a lower-severity alert with no approval, because the password is already known.
- **False positives:** a phone with poor signal, or an app that keeps retrying. Check whether the
  sign-in came from the user's usual device and IP.
- **Testing:** 4 and 5 denials, approval at 10 and 11 minutes, denials after approval.
- **Response / gaps:** revoke sessions, reset the password and contact the user another way. One
  careless approval evades it, so alert on new-device sign-ins and move to number matching or passkeys.

## Drill 3: malicious OAuth app
- **Data:** Google Workspace or Microsoft 365 audit logs: user, app ID, publisher, scopes granted.
- **Logic:** consent event `WHERE app NOT IN approved AND scopes include mail, files or offline access`.
  Raise severity if the app is new to the company or several users approve it within a day.
- **False positives:** real new productivity tools. Keep an approved list by **app ID**, not by name,
  because names can be copied.
- **Testing:** an approved app, an unknown app with a harmless scope, an unknown app with mail access.
- **Response / gaps:** revoke the grant. A password reset alone may not remove it. Best prevention is
  requiring admin approval.

## Drill 4: stolen AWS key
- **Data:** CloudTrail: `userIdentity.accessKeyId`, `sourceIPAddress`, `userAgent`, `eventName`, `errorCode`.
- **Logic:** a long-lived key used from an ASN not seen for that key in 30 days. Raise severity for
  `GetCallerIdentity` followed by many `List*` calls or `AccessDenied` errors.
- **False positives:** new CI runners, travelling engineers, calls made by AWS services (the source is
  a service name, not an IP). Tune per key.
- **Testing:** known and new ASN, a service name as the source, a test key used from another network.
- **Response / gaps:** disable the key, then review everything it did, including new users and keys.
  An attacker working from inside your own cloud network evades it, so prefer short-lived credentials.

## Drill 5: cloud logging turned off
- **Data:** CloudTrail management events, sent to a separate account the attacker can't change.
- **Logic:** `eventName IN (StopLogging, DeleteTrail, UpdateTrail, PutEventSelectors)`, including denied
  attempts. No threshold: one is enough.
- **False positives:** infrastructure-as-code changes. Match them to an approved change and the expected
  role **and** pipeline, and lower the severity rather than dropping the alert.
- **Testing:** success, denied, and the pipeline role used from an unexpected IP.
- **Response / gaps:** critical. Turn logging back on and review that identity. Also alert when **logs
  stop arriving**, because that catches methods you didn't list.

## Drill 6: shell in a container
- **Data:** Kubernetes audit logs: user, verb, resource, subresource, namespace. Runtime sensor for
  the processes.
- **Logic:** `subresource = "exec" AND namespace IN production AND user NOT IN break_glass_group`.
- **False positives:** engineers debugging. Allow it only with an open incident or ticket, and still log it.
- **Testing:** exec in dev and production, an approved user with and without a ticket.
- **Response / gaps:** identify the user and what ran. A shell started through an application exploit never
  touches the Kubernetes API, so you need runtime detection as well.

## Drill 7: DNS exfiltration
- **Data:** DNS resolver logs: client, query name, record type, response.
- **Logic:** group by client and parent domain over 1 hour. Many **distinct** subdomains, long names, and
  a domain that is new to the company.
- **False positives:** content delivery networks, antivirus lookups and some telemetry look the same.
  Allowlist specific parent domains after review.
- **Testing:** simulated tunnel traffic in a lab, a busy normal host, 30-day backtest.
- **Response / gaps:** isolate the host and find the process. Slow transfers and DNS over HTTPS evade it,
  so force clients to use the company resolver.

## Drill 8: LSASS dump
- **Data:** endpoint (EDR) telemetry or Sysmon Event ID 10 (process access): source process, target, access
  rights.
- **Logic:** `target = lsass.exe AND access includes memory read AND source NOT IN known security tools`.
  Match known tools by signature and path, not only by name. Also catch `comsvcs.dll` with `MiniDump`.
- **False positives:** antivirus, EDR and some management agents.
- **Testing:** an Atomic Red Team test for LSASS on an isolated test machine, plus normal hosts.
- **Response / gaps:** isolate the host and reset exposed credentials, privileged ones first. Attackers may
  bypass the sensor, so turn on LSA protection and Credential Guard, and watch for sensors going quiet.

## Drill 9: mass repository cloning
- **Data:** GitHub audit log with Git events: actor, action (`git.clone`), repo, token, IP. Check that Git
  events are collected, because they are kept only for a short time and need a suitable plan.
- **Logic:** group by actor over 1 hour. Distinct private repos cloned is at least 20 **and** well above
  that person's normal, or the IP is new.
- **False positives:** CI, backup jobs, a new laptop on day one. Give service accounts their own baseline.
- **Testing:** 19 and 20 repos, one repo cloned 100 times (must not fire), CI activity.
- **Response / gaps:** revoke the token, list what was cloned, and rotate secrets found in those repos. Slow
  cloning evades it, so add a daily count.

## Drill 10: insider lookup of customer records
- **Data:** the internal support tool's audit log: employee, customer ID, action, ticket ID, time.
- **Logic:** record views with no linked ticket, at least 10 distinct customers a day. Also any view of a
  watched account, a colleague or the employee's own record.
- **False positives:** team leads, quality reviews, calls before a ticket exists. Compare people with the
  same role and allow a delay for tickets.
- **Testing:** views with and without a ticket, a ticket created 20 minutes later, a team lead's normal day.
- **Response / gaps:** sensitive. Involve legal and HR, limit who sees the alert, and don't assume guilt.
  Fake tickets evade it, so sample them. Prevention: require a ticket before the record opens.

# Mock interview guidance

**10 million alerts:** stream the input instead of loading it, keep only one entry per dedupe key, and split
the work by key across workers. Dict lookups keep it O(n), and the final sort covers unique alerts only.

**200 alerts a day:** sample and label them, find the top causes, fix narrowly, and measure again. Consider
raising the threshold, adding context or combining weak signals. Check that known attacks still fire.

**Silent for six months:** no news isn't proof. Check that logs still arrive with the same field names, replay
a known-bad event, and run a simulation. Schedule that test.

**Attacker knows the rule:** they go slower, use many sources or change tools. Answer with layers: different
data, longer windows, and signals they can't easily avoid.

**Pipeline design, a good outline:** idea or threat intel -> rule and tests in git -> review -> CI runs unit
tests and a backtest -> deploy in silent mode -> tune -> live -> dedupe -> enrich -> route by severity ->
Slack or ticket -> analyst feedback returns to the rule. Watch log volume, delay, rule errors and precision.
Every rule has an owner and a runbook.

**Adding AI triage:** first run it in shadow mode beside humans and compare. Then allow it to auto-close only
narrow, low-severity types through code rules. Validate output, treat log text as hostile, keep an audit trail,
re-check a sample, and have an off switch. Go or no-go depends on missed attacks.

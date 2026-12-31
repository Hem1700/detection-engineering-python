# Level 12 exercises

## Q1: `re.search(r"from (.*) port", "from a port 1 from b port 2").group(1)` gives?

- A) `a`, as the search stops at the first match
- B) `b`, as the search begins from the far end
- C) `a port 1 from b`, as `.*` takes all it can
- D) `None`, as the text has two possible matches

## Q2: 2% of a source's records stop parsing after a vendor update. Best first response?

- A) Set them aside, alert the team and replay them later
- B) Skip them, as 98% coverage is still very strong
- C) Stop the pipeline until the parser is corrected
- D) Loosen the parser until every record gets through

## Q3: why normalise before running rules instead of inside each rule?

- A) It makes every rule run faster on large volumes
- B) It lets one rule cover sources added later on
- C) It means that raw logs no longer need storing
- D) It removes false positives caused by bad fields

## Q4: write it

Write a pattern that captures the IP and the status from `10.0.0.5 - GET /admin 403`. What would an attacker
put in the path to confuse it?

Answers: `solutions/answers_advanced.md`

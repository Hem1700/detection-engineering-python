# Level 13 exercises

## Q1: a teammate adds the filter `{"user|startswith": "svc_"}` to cut noise. Main risk?

- A) It slows the engine, as text matching costs time
- B) It breaks validation, as filters need a full name
- C) It hides only service accounts, so risk stays low
- D) Anyone who can name an account `svc_` is invisible

## Q2: which CI gate gives the most protection against a rule that silently stops working?

- A) Replaying a stored real attack through each rule
- B) Checking that each rule has a title and an owner
- C) Checking that each rule file is valid, clean YAML
- D) Requiring two reviewers on every rule change made

## Q3: a rule reads a field the vendor renamed. The engine treats missing as "no match". Result?

- A) The rule errors, and the error list shows it
- B) The rule goes quiet and looks perfectly healthy
- C) The rule fires on everything until it is fixed
- D) The rule fails validation at the next CI run

## Q4: design (10 minutes, spoken)

Design how a rule goes from pull request to production for 300 rules. Cover tests, backtest, silent mode,
rollback, ownership and how you retire a rule.

Answers: `solutions/answers_advanced.md`

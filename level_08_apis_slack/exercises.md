# Level 8 exercises

## Q1: the threat-intel API times out while enriching an alert. Best behaviour?

- A) Send the alert, with its intel marked unknown
- B) Drop the alert, as it cannot be judged now
- C) Send the alert, with its intel marked clean
- D) Hold the alert, until the API answers again

## Q2: which response is most worth retrying after a wait?

- A) 401, as the login may work the next time
- B) 404, as the record may appear a bit later
- C) 429, as the server asked you to slow down
- D) 400, as the request may be read correctly

## Q3: where should the Slack webhook URL live?

- A) In the code, as webhooks can only post text
- B) In the README, so that the team can find it
- C) In a private git repo, as access is limited
- D) In a secret store, read when the job starts

## Q4: write it

Write out the `requests.post` call that sends "Test alert" to `webhook_url`.

Answers: `solutions/answers.md`

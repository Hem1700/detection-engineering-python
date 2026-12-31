# Level 16 exercises

## Q1: the job saves its cursor, then crashes before sending three alerts. After the restart?

- A) The alerts are lost, as the job moves past them
- B) The alerts are sent twice, as the job repeats
- C) The alerts are sent once, as the cursor is safe
- D) The job stops, as it sees that sends are missing

## Q2: which check best proves that the whole pipeline works right now?

- A) A dashboard with the CPU and memory of each job
- B) A daily report on how many alerts were created
- C) A log line each time that a job runs correctly
- D) A regular fake attack that must create an alert

## Q3: Slack is down for 30 minutes and alerts pile up. Best design?

- A) Drop the alerts, as they will be stale later on
- B) Retry each alert forever, holding up the pipeline
- C) Queue them, and page through a second channel
- D) Write them to a log file, and read it the next day

## Q4: design (10 minutes, spoken)

A source sends events up to 6 hours late. Your spray rule uses a 10-minute window. Describe your options and
what each one costs.

Answers: `solutions/answers_advanced.md`

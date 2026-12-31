# Level 11 exercises

## Q1: your detector uses arrival time, and one log source is delayed by 40 minutes. What breaks?

- A) Nothing, as each event is still counted exactly once
- B) Old events bunch together, giving false bursts
- C) The events are dropped, as they are out of order
- D) Only the alert's time is wrong, not the logic

## Q2: what is the main benefit of a cooldown per source?

- A) It lowers memory use, as less state is stored
- B) It improves recall, as more attacks are found
- C) One attack makes one alert, not hundreds
- D) It removes false positives from shared IPs

## Q3: the two-pointer window needs which condition?

- A) Events sorted by time, oldest to newest
- B) Events that all belong to a single user
- C) No two events with the same timestamp
- D) A window that is a whole number of minutes

## Q4: design (5 minutes, spoken)

Your spray detector handles 50,000 events a second on 20 workers. How do you split the events so that
each worker still sees everything it needs? What goes wrong if one IP sends 40% of the traffic?

Answers: `solutions/answers_advanced.md`

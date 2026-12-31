# Level 18 exercises

## Q1: a stolen service key is also used by the real deploy job. What do you do first?

- A) Watch the key for a day, to learn what the attacker is looking for
- B) Delete the key at once, and let the deploy team find out from errors
- C) Give the job a new key now, and disable the stolen one in minutes
- D) Block the attacker's IP, as the key is then useless to the attacker

## Q2: a log shows 500 reads, but only 80 different files. Which report line is best?

- A) "500 files were stolen", as each read is a separate copy of the data
- B) "80 different files were read", with the times, the key and the bucket
- C) "Up to 500 files were read", as it is safer to give the higher number
- D) "Some files were read", as exact numbers may change later on

## Q3: your pivot from one stolen account now lists 60 of the 70 employees. What is most likely?

- A) The attacker has moved widely, as a stolen account often leads to more
- B) The start time is set too early, so that normal activity looks new
- C) The logs hold duplicate records, so that each person is counted again
- D) The pivot went through a shared IP, such as an office, VPN or proxy

## Q4: design (10 minutes, spoken)

You must build a tool that runs this kind of pivot automatically for every confirmed account takeover. Which
sources and keys would you link? How do you stop it from accusing the whole company? What may it do without a
human, and what must wait for one? How would you measure whether it helps?

Answers: `solutions/answers_advanced.md`

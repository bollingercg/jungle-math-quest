# Rounding

- topic_id: rounding
- name: Rounding
- color: navy
- tip: Look at the digit to the right of the place you are rounding to. 5 or more? Round UP. 4 or less? Stay the SAME!

This is a custom topic. It is off for every explorer until a grown-up turns it on (Grown-ups, pick an explorer, TOPICS). See `banks.py` for the format.

## Problems

### round-t01
- category: rounding
- answer_type: number
- n: 11-99
- n_expert: 101-999
- question: Round {n} to the nearest 10.
- answer: (n + 5) // 10 * 10
- hint: Look at the ones digit of {n}. 5 or more rounds up. 4 or less stays the same.
- explain: The ones digit of {n} is {n % 10}, so {n} rounds to {(n + 5) // 10 * 10}.
- tablet: {n} is near ?

### round-t02
- category: rounding
- answer_type: number
- n: 101-999
- n_expert: 1001-9999
- question: Round {n:,} to the nearest 100.
- answer: (n + 50) // 100 * 100
- hint: Look at the tens digit of {n:,}. 5 or more rounds up. 4 or less stays the same.
- explain: The tens digit of {n:,} is {n // 10 % 10}, so {n:,} rounds to {(n + 50) // 100 * 100:,}.
- tablet: {n:,} is near ?

### round-t03
- category: rounding
- answer_type: number
- n: 1001-9999
- n_expert: 10001-99999
- question: Round {n:,} to the nearest 1,000.
- answer: (n + 500) // 1000 * 1000
- hint: Look at the hundreds digit of {n:,}. 5 or more rounds up. 4 or less stays the same.
- explain: The hundreds digit of {n:,} is {n // 100 % 10}, so {n:,} rounds to {(n + 500) // 1000 * 1000:,}.
- tablet: {n:,} is near ?

### round-t04
- category: rounding
- answer_type: yes_no
- n: 11-99
- n_expert: 101-999
- shift: 0-1
- right: = (n + 5) // 10 * 10
- guess: = right + 10 * shift
- question: Does {n} round to {guess} when you round to the nearest 10?
- answer: guess == right
- hint: Look at the ones digit of {n}. Does it round up or stay the same?
- explain: {n} rounds to {right}, so the answer is {"yes" if guess == right else "no"}.
- tablet: {n} is near ?

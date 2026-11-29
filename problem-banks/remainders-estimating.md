# Remainders, Estimating & Problem Solving

- topic_id: remainders_estimating
- name: Remainders, Estimating & Problem Solving
- color: lavender
- tip: Is the total a multiple of the divisor? If not, there is a REMAINDER. Read the question to decide: do you need the quotient, the remainder, or one more?

A custom topic, off until a grown-up turns it on (Grown-ups, pick an explorer, TOPICS). It follows the family letter for this unit: dividing when the total is not a multiple of the divisor, estimating to check that a quotient is reasonable, and deciding whether a word problem's answer is the quotient, the remainder, or the quotient plus one. See `banks.py` for the format.

The built-in Remainder Challenge topic only appears at Challenge Relic dig sites. This topic gives the unit dig sites of its own and adds estimation and remainder-interpretation practice.

Most problems are templates, so the numbers change every time. The fixed problems near the end are the letter's own lemonade, crayon and egg-carton questions.

## Categories

- `left_over`: yes or no, is the total a multiple of the divisor, or will any be left over?
- `quotient_remainder`: find the quotient and the remainder
- `use_quotient`: the answer is the quotient only, such as how many full teams
- `use_remainder`: the answer is the remainder only, such as how many are left for the teacher
- `round_up`: the answer is the quotient plus one, such as the fewest vans or cartons
- `multi_step`: add or multiply first, then divide
- `estimate`: use a compatible number to estimate a quotient
- `reasonable`: yes or no, is someone's answer reasonable or correct?

## Problems

### rem-t01
- category: left_over
- answer_type: yes_no
- thing: ice cubes | grapes | stickers | pretzels | marbles
- b: 2-6
- b_expert: 3-9
- n: 10-40
- n_expert: 40-150
- question: There are {n} {thing} and {b} friends. Each friend gets the same number. Will any {thing} be left over?
- answer: n % b != 0
- hint: Is {n} a multiple of {b}? Count by {b}s and see if you land on {n}.
- explain: {b} × {n // b} = {b * (n // b)}, so {n} ÷ {b} = {n // b} with {n % b} left over. {"Some are left over." if n % b else "None are left over."}
- tablet: {n} ÷ {b} = ? R ?

### rem-t02
- category: left_over
- answer_type: yes_no
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- n: 7-31
- n_expert: 31-99
- question: Part A: {name} shares {n} crayons between 2 people. Each person gets the same number. Will any crayons be left over?
- answer: n % 2 == 1
- hint: Is {n} even or odd? Even numbers split into 2 equal groups with none left over.
- explain: {n} is {"odd" if n % 2 else "even"}, so {"1 crayon is" if n % 2 else "no crayons are"} left over.
- tablet: {n} ÷ 2 = ? R ?
- question_b: Part B: How many crayons does each person get?
- answer_type_b: number
- answer_b: n // 2
- hint_b: Find the biggest number that, doubled, is not more than {n}.
- explain_b: 2 × {n // 2} = {2 * (n // 2)}, so each person gets {n // 2}.
- tablet_b: 2 × ? = {2 * (n // 2)}

### rem-t03
- category: left_over
- answer_type: yes_no
- b: 2-6
- b_expert: 3-9
- k: 3-12
- k_expert: 12-60
- r: 0-5
- where: r < b
- n: = b * k + r
- question: Is {n} a multiple of {b}?
- answer: r == 0
- hint: Skip-count by {b}s. Do you land exactly on {n}?
- explain: {n} ÷ {b} = {n // b} R {n % b}, so {n} is {"" if r == 0 else "not "}a multiple of {b}.
- tablet: {b}, {b * 2}, {b * 3}, ...

### rem-t04
- category: quotient_remainder
- answer_type: number
- b: 2-6
- b_expert: 3-9
- q: 3-12
- q_expert: 12-99
- r: 1-8
- where: r < b
- n: = b * q + r
- question: Part A: {n} ÷ {b}. What is the quotient?
- answer: q
- hint: What is the biggest number you can multiply by {b} without going over {n}?
- explain: {b} × {q} = {b * q}, and {b} × {q + 1} = {b * (q + 1)} is too big. The quotient is {q}.
- tablet: {b} × ? ≤ {n}
- question_b: Part B: {n} ÷ {b} = {q} R ___. What is the remainder?
- answer_b: r
- hint_b: Subtract {n} − {b * q}.
- explain_b: {n} − {b * q} = {r}. The remainder {r} is smaller than {b}, so it is correct.
- tablet_b: {n} − {b * q} = ?

### rem-t05
- category: use_quotient
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- cost: 2-6
- cost_expert: 3-9
- m: 13-40
- m_expert: 40-200
- where: m % cost != 0
- question: {name} has ${m}. Each book at the book fair costs ${cost}. How many books can {name} buy?
- answer: m // cost
- hint: Divide {m} ÷ {cost}. The leftover dollars are not enough for another book.
- explain: {m} ÷ {cost} = {m // cost} R {m % cost}. {name} can buy {m // cost} books and has ${m % cost} left. Use the quotient.
- tablet: {m} ÷ {cost} = ? R ?

### rem-t06
- category: use_quotient
- answer_type: number
- sport: soccer | kickball | basketball | volleyball
- b: 3-6
- b_expert: 4-9
- n: 13-45
- n_expert: 45-150
- where: n % b != 0
- question: Part A: {n} kids want to play {sport}. Each team needs exactly {b} kids. How many full teams can they make?
- answer: n // b
- hint: Divide {n} ÷ {b}. Only full teams count.
- explain: {n} ÷ {b} = {n // b} R {n % b}. There are {n // b} full teams. Use the quotient.
- tablet: {n} ÷ {b} = ? R ?
- question_b: Part B: How many kids are not on a full team?
- answer_b: n % b
- hint_b: {b} × {n // b} = {b * (n // b)}. How many of the {n} kids is that short?
- explain_b: {n} − {b * (n // b)} = {n % b}. Use the remainder.
- tablet_b: {n} − {b * (n // b)} = ?

### rem-t07
- category: use_remainder
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- thing: stickers | cookies | baseball cards | beads
- b: 3-6
- b_expert: 4-9
- n: 13-45
- n_expert: 45-200
- where: n % b != 0
- question: {name} shares {n} {thing} equally among {b} friends. Each friend gets as many as possible. {name} keeps the {thing} that are left over. How many does {name} keep?
- answer: n % b
- hint: Divide {n} ÷ {b}. The answer is the remainder.
- explain: {n} ÷ {b} = {n // b} R {n % b}. Each friend gets {n // b} and {name} keeps {n % b}. Use the remainder.
- tablet: {n} ÷ {b} = ? R ?

### rem-t08
- category: round_up
- answer_type: number
- ride: van | car | rowboat | golf cart
- b: 3-6
- b_expert: 4-9
- n: 13-45
- n_expert: 45-150
- where: n % b != 0
- question: {n} people are going on a trip. Each {ride} holds {b} people. What is the fewest number of {ride}s they need so everyone can go?
- answer: n // b + 1
- hint: Divide {n} ÷ {b}. Do the leftover people need a {ride} too?
- explain: {n} ÷ {b} = {n // b} R {n % b}. {n // b} {ride}s are full, and the {n % b} left over need 1 more. {n // b} + 1 = {n // b + 1}.
- tablet: {n} ÷ {b} = ? R ?

### rem-t09
- category: round_up
- answer_type: number
- thing: cupcakes | muffins | cookies | donuts
- box: = 4 + 2 * k
- k: 0-2
- k_expert: 1-4
- n: 13-40
- n_expert: 40-150
- where: n % box != 0
- question: Part A: A bakery packs {n} {thing} into boxes. Each box holds {box}. How many boxes can be filled all the way?
- answer: n // box
- hint: Divide {n} ÷ {box}. Count only the full boxes.
- explain: {n} ÷ {box} = {n // box} R {n % box}. {n // box} boxes are full.
- tablet: {n} ÷ {box} = ? R ?
- question_b: Part B: What is the fewest number of boxes needed to pack all {n} {thing}?
- answer_b: n // box + 1
- hint_b: The {n % box} leftover {thing} need a box too.
- explain_b: {n // box} full boxes + 1 box for the {n % box} left over = {n // box + 1} boxes. Add 1 to the quotient.
- tablet_b: {n // box} + 1 = ?

### rem-t10
- category: multi_step
- answer_type: number
- name: Miss Wong | Mr. Diaz | Grandma | Farmer Lee
- a: 10-30
- a_expert: 20-90
- c: 20-50
- c_expert: 50-200
- box: 6-6
- box_expert: 6-12
- where: (a + c) % box != 0
- question: Part A: {name} has {a} eggs. The chickens lay {c} more. How many eggs does {name} have in all?
- answer: a + c
- hint: In all means add. {a} + {c} = ?
- explain: {a} + {c} = {a + c} eggs.
- tablet: {a} + {c} = ?
- question_b: Part B: Each carton holds {box} eggs. What is the fewest number of cartons {name} needs for all {a + c} eggs?
- answer_b: (a + c) // box + 1
- hint_b: Divide {a + c} ÷ {box}. Do the leftover eggs need a carton too?
- explain_b: {a + c} ÷ {box} = {(a + c) // box} R {(a + c) % box}. The {(a + c) % box} leftover eggs need one more carton, so {(a + c) // box} + 1 = {(a + c) // box + 1}.
- tablet_b: {a + c} ÷ {box} = ? R ?

### rem-t11
- category: multi_step
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- p: 2-4
- p_expert: 3-8
- k: 5-10
- k_expert: 8-12
- b: 3-5
- b_expert: 4-9
- where: (p * k) % b != 0
- question: Part A: {name} buys {p} packs of pencils. Each pack has {k} pencils. How many pencils does {name} have?
- answer: p * k
- hint: Multiply {p} × {k}.
- explain: {p} × {k} = {p * k} pencils.
- tablet: {p} × {k} = ?
- question_b: Part B: {name} shares all {p * k} pencils equally with {b} friends and keeps the extras. How many pencils does each friend get?
- answer_b: (p * k) // b
- hint_b: Divide {p * k} ÷ {b}. Each friend gets the quotient.
- explain_b: {p * k} ÷ {b} = {(p * k) // b} R {(p * k) % b}. Each friend gets {(p * k) // b}, and {name} keeps {(p * k) % b}.
- tablet_b: {p * k} ÷ {b} = ? R ?

### rem-t12
- category: multi_step
- answer_type: number
- b: 3-6
- b_expert: 4-9
- n: 13-45
- n_expert: 45-150
- where: n % b != 0
- thing: cookies | crackers | marbles | stamps
- question: There are {n} {thing} to share equally among {b} kids with none left over. What is the fewest number of {thing} you must add?
- answer: b - n % b
- hint: {n} ÷ {b} = {n // b} R {n % b}. What is the next multiple of {b} after {n}?
- explain: The next multiple of {b} is {b * (n // b + 1)}, and {b * (n // b + 1)} − {n} = {b - n % b}.
- tablet: {n} + ? = {b} × ?

### rem-t13
- category: estimate
- answer_type: number
- b: 2-6
- b_expert: 3-9
- t: 2-9
- d: 1-4
- d_expert: 1-40
- big: = b * t * 10
- big_expert: = b * t * 100
- n: = big + d
- question: Estimate {n:,} ÷ {b}. {big:,} is a compatible number close to {n:,}. What is {big:,} ÷ {b}?
- answer: big // b
- hint: Use a basic fact. {b * t} ÷ {b} = {t}. Then think about place value.
- explain: {big:,} ÷ {b} = {big // b:,}, so {n:,} ÷ {b} is about {big // b:,}.
- tablet: {big:,} ÷ {b} = ?

### rem-t14
- category: estimate
- answer_type: number
- b: 3-6
- b_expert: 3-9
- t: 2-9
- r: 1-8
- where: r < b
- q: = t * 10 + r
- q_expert: = t * 100 + r * 3
- n: = b * q + r
- est: = q // 10 * 10
- est_expert: = q // 100 * 100
- fact: = est // 10
- fact_expert: = est // 100
- question: Part A: Estimate first. {n:,} ÷ {b} is close to {b * est:,} ÷ {b}. What is {b * est:,} ÷ {b}?
- answer: est
- hint: {b * est:,} is a compatible number. Use the basic fact {b} × {fact} = {b * fact}, then think about place value.
- explain: {b * est:,} ÷ {b} = {est}, so the quotient should be about {est}.
- tablet: {b * est:,} ÷ {b} = ?
- question_b: Part B: Now find the exact quotient. {n:,} ÷ {b} = ___ R {r}.
- answer_b: q
- hint_b: Your estimate was {est}. Start with {b} × {est} = {b * est:,}. How many more {b}s fit?
- explain_b: {b} × {q} = {b * q:,}, and {b * q:,} + {r} = {n:,}. {q} is close to the estimate {est}, so the answer is reasonable.
- tablet_b: {b} × ? + {r} = {n:,}

### rem-t15
- category: reasonable
- answer_type: yes_no
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- b: 2-5
- b_expert: 3-9
- q: 11-29
- q_expert: 31-199
- r: 1-4
- r_expert: 1-8
- s: 0-3
- where: r < b
- n: = b * q + r
- claim: = q * 10 if s == 1 else q // 10 if s == 2 else q
- question: {name} says {n:,} ÷ {b} = {claim:,} R {r}. Use estimation. Is the answer reasonable?
- answer: claim == q
- hint: {b} × 10 = {b * 10} and {b} × 100 = {b * 100}. Is {n:,} closer to {b * 10} or {b * 100}? That tells you if the quotient is in the ones, tens, or hundreds.
- explain: {n:,} ÷ {b} = {q} R {r}, so {claim:,} R {r} is {"reasonable" if claim == q else "not reasonable"}.
- tablet: {b} × {claim} = ?

### rem-t16
- category: reasonable
- answer_type: yes_no
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- b: 3-6
- b_expert: 4-9
- q: 3-9
- q_expert: 10-40
- r: 1-5
- r_expert: 1-8
- s: 0-1
- where: r < b
- n: = b * q + r
- cq: = q - s
- cr: = r + s * b
- question: {name} says {n} ÷ {b} = {cq} R {cr}. Is that correct?
- answer: s == 0
- hint: Check two things. Does {b} × {cq} + {cr} = {n}? Is the remainder {cr} smaller than {b}?
- explain: {n} ÷ {b} = {q} R {r}, so {name} is {"right" if s == 0 else "not right. A remainder must be smaller than the divisor, so one more group fits"}.
- tablet: {b} × {cq} + {cr} = ?

### rem-f01
- category: left_over
- answer_type: yes_no
- question: Part A: There are 5 of us having lemonade. There are 16 ice cubes in the tray. If each of us gets the same number of ice cubes, will any be left over?
- answer: yes
- hint: Is 16 a multiple of 5? Count by 5s: 5, 10, 15, 20.
- explain: 16 is not a multiple of 5, so some ice cubes are left over.
- tablet: 16 ÷ 5 = ? R ?
- question_b: Part B: How many ice cubes does each person get?
- answer_type_b: number
- answer_b: 3
- hint_b: 5 × 3 = 15. Does 5 × 4 fit in 16?
- explain_b: 5 × 3 = 15, and 5 × 4 = 20 is too many. Each person gets 3.
- tablet_b: 5 × ? ≤ 16
- question_c: Part C: How many ice cubes are left over?
- answer_type_c: number
- answer_c: 1
- hint_c: 16 − 15 = ?
- explain_c: 16 ÷ 5 = 3 R 1, so 1 ice cube is left over.
- tablet_c: 16 − 15 = ?

### rem-f02
- category: left_over
- answer_type: yes_no
- question: Part A: You share 15 crayons between 2 people. Will any crayons be left over?
- answer: yes
- hint: Is 15 even or odd?
- explain: 15 is odd, so it can't split into 2 equal groups. 1 crayon is left over.
- tablet: 15 ÷ 2 = ? R ?
- question_b: Part B: How many crayons does each person get?
- answer_type_b: number
- answer_b: 7
- hint_b: 2 × 7 = 14. Does 2 × 8 fit in 15?
- explain_b: 15 ÷ 2 = 7 R 1. Each person gets 7.
- tablet_b: 2 × ? ≤ 15

### rem-f03
- category: left_over
- answer_type: yes_no
- question: You share 24 crayons between 2 people. Will any crayons be left over?
- answer: no
- hint: Is 24 even or odd?
- explain: 24 is even, so 24 ÷ 2 = 12 with none left over.
- tablet: 24 ÷ 2 = ?

### rem-f04
- category: left_over
- answer_type: yes_no
- question: There are 4 of us having lemonade and 20 ice cubes. If each of us gets the same number, will any ice cubes be left over?
- answer: no
- hint: Is 20 a multiple of 4? Count by 4s.
- explain: 4 × 5 = 20, so 20 is a multiple of 4. Each person gets 5 and none are left over.
- tablet: 20 ÷ 4 = ?

### rem-f05
- category: multi_step
- answer_type: number
- question: Part A: Miss Wong has 18 eggs. She gets 76 more eggs from her chickens. How many eggs does she have now?
- answer: 94
- hint: Add 18 + 76.
- explain: 18 + 76 = 94 eggs.
- tablet: 18 + 76 = ?
- question_b: Part B: Each carton holds 6 eggs. What is the fewest number of cartons she needs for all the eggs?
- answer_b: 16
- hint_b: 94 ÷ 6 = ? R ?. Do the leftover eggs need a carton too?
- explain_b: 94 ÷ 6 = 15 R 4. The 4 leftover eggs need one more carton, so 15 + 1 = 16 cartons.
- tablet_b: 94 ÷ 6 = ? R ?

### rem-f06
- category: use_remainder
- answer_type: number
- question: Part A: Miss Wong puts 94 eggs in cartons of 6. How many cartons can she fill all the way?
- answer: 15
- hint: 6 × 15 = 90. Does 6 × 16 fit in 94?
- explain: 94 ÷ 6 = 15 R 4, so 15 cartons are full.
- tablet: 94 ÷ 6 = ? R ?
- question_b: Part B: How many eggs are in the last carton, the one that isn't full?
- answer_b: 4
- hint_b: 94 − 90 = ?
- explain_b: The remainder is 4, so the last carton has 4 eggs.
- tablet_b: 94 − 90 = ?

### rem-f07
- category: reasonable
- answer_type: yes_no
- question: Leo says 283 ÷ 4 = 7 R 3. Use estimation. Is his answer reasonable?
- answer: no
- hint: 280 ÷ 4 is a compatible-number estimate. What is 28 ÷ 4? Then think tens.
- explain: 280 ÷ 4 = 70, so the quotient should be about 70. The real answer is 70 R 3, not 7 R 3.
- tablet: 280 ÷ 4 = ?

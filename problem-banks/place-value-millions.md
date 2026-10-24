# Place Value to the Millions

- topic_id: place_value_millions
- name: Place Value to the Millions
- color: gray
- tip: Each place is worth 10 times the place to its right. Line the digits up under their places and the number is easy to read!

A custom topic, off until a grown-up turns it on (Grown-ups, pick an explorer, TOPICS). Explorer rank uses numbers up to 999,999; Expert rank goes up to the millions.

Skills: the value of a digit, which digit is in a place, ten times as much, comparing, rounding, expanded form, and number names. Number names come from `words(n)`, so any number can be written out in English.

Digit slots: `a` is the hundred thousands digit, `b` ten thousands, `c` thousands, `d` hundreds, `e` tens, `f` ones, and `g` millions (only Expert has one).

## Problems

### pvm-t01
- category: digit_value
- answer_type: number
- a: 1-9
- a_expert: 0-9
- b: 0-9
- c: 0-9
- d: 0-9
- e: 0-9
- f: 0-9
- g: 0-0
- g_expert: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- p: 1-5
- p_expert: 1-6
- pname: = "tens" if p == 1 else "hundreds" if p == 2 else "thousands" if p == 3 else "ten thousands" if p == 4 else "hundred thousands" if p == 5 else "millions"
- where: n // 10 ** p % 10 != 0
- question: In {n:,}, what is the value of the digit in the {pname} place?
- answer: (n // 10 ** p % 10) * 10 ** p
- hint: Count places from the right: ones, tens, hundreds, thousands... Then multiply the digit by what its place is worth.
- explain: The digit in the {pname} place is {n // 10 ** p % 10}, so its value is {(n // 10 ** p % 10) * 10 ** p:,}.
- tablet: {n:,}

### pvm-t02
- category: digit_in_place
- answer_type: number
- a: 1-9
- a_expert: 0-9
- b: 0-9
- c: 0-9
- d: 0-9
- e: 0-9
- f: 0-9
- g: 0-0
- g_expert: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- p: 0-5
- p_expert: 0-6
- pname: = "ones" if p == 0 else "tens" if p == 1 else "hundreds" if p == 2 else "thousands" if p == 3 else "ten thousands" if p == 4 else "hundred thousands" if p == 5 else "millions"
- question: In {n:,}, which digit is in the {pname} place?
- answer: n // 10 ** p % 10
- hint: Start at the right with the ones place and count to the left: ones, tens, hundreds, thousands...
- explain: Counting from the right, the digit in the {pname} place of {n:,} is {n // 10 ** p % 10}.
- tablet: {n:,}

### pvm-t03
- category: digit_value
- answer_type: number
- a: 1-9
- a_expert: 0-9
- b: 0-9
- c: 0-9
- d: 0-9
- e: 0-9
- f: 0-9
- g: 0-0
- g_expert: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- p: 1-5
- p_expert: 1-6
- pname: = "tens" if p == 1 else "hundreds" if p == 2 else "thousands" if p == 3 else "ten thousands" if p == 4 else "hundred thousands" if p == 5 else "millions"
- where: n // 10 ** p % 10 != 0
- question: Part A: In {n:,}, which digit is in the {pname} place?
- answer: n // 10 ** p % 10
- hint: Start at the right with the ones place and count to the left.
- explain: The digit in the {pname} place of {n:,} is {n // 10 ** p % 10}.
- tablet: {n:,}
- question_b: Part B: What is the value of the {n // 10 ** p % 10} in the {pname} place of {n:,}?
- answer_b: (n // 10 ** p % 10) * 10 ** p
- hint_b: Multiply {n // 10 ** p % 10} by what the {pname} place is worth.
- explain_b: {n // 10 ** p % 10} in the {pname} place is worth {(n // 10 ** p % 10) * 10 ** p:,}.
- tablet_b: value of the {n // 10 ** p % 10}

### pvm-t04
- category: ten_times
- answer_type: number
- d: 1-9
- k: 0-3
- gap: 1-2
- gap_expert: 1-3
- small: = d * 10 ** k
- big: = d * 10 ** (k + gap)
- question: {big:,} is how many times as much as {small:,}?
- answer: 10 ** gap
- hint: Both numbers have a {d}. How many places to the left did the {d} move?
- explain: The {d} moved {gap} {"place" if gap == 1 else "places"} to the left. Each place is worth 10 times the one before it, so {big:,} is {10 ** gap:,} times as much as {small:,}.
- tablet: {small:,} to {big:,}

### pvm-t05
- category: compare
- answer_type: number
- a: 200000-799999
- a_expert: 2000000-7999999
- r: 1-4
- r_expert: 1-5
- shift: 0-8
- b: = a + (shift - 4) * 10 ** r
- where: shift != 4
- question: Which number is greater, {a:,} or {b:,}?
- answer: max(a, b)
- hint: Line the numbers up and compare from the left. The first place where the digits differ decides.
- explain: {max(a, b):,} is greater than {min(a, b):,}.
- tablet: {a:,} or {b:,}?

### pvm-t06
- category: compare
- answer_type: yes_no
- a: 200000-799999
- a_expert: 2000000-7999999
- r: 1-4
- r_expert: 1-5
- shift: 0-8
- b: = a + (shift - 4) * 10 ** r
- where: shift != 4
- question: Is {a:,} greater than {b:,}?
- answer: a > b
- hint: Compare the digits from the left. The first place where they differ decides.
- explain: {a:,} is {"greater" if a > b else "less"} than {b:,}, so the answer is {"yes" if a > b else "no"}.
- tablet: {a:,} ? {b:,}

### pvm-t07
- category: more_less
- answer_type: number
- n: 100000-800000
- n_expert: 1000000-8000000
- p: 2-5
- p_expert: 2-6
- step: = 10 ** p
- question: What is {step:,} more than {n:,}?
- answer: n + step
- hint: Adding {step:,} changes only one place, unless it carries. Which place?
- explain: {n:,} + {step:,} = {n + step:,}.
- tablet: {n:,} + {step:,}

### pvm-t08
- category: more_less
- answer_type: number
- n: 100000-900000
- n_expert: 1000000-9000000
- p: 2-5
- p_expert: 2-6
- step: = 10 ** p
- where: n > step
- question: What is {step:,} less than {n:,}?
- answer: n - step
- hint: Taking away {step:,} changes only one place, unless you have to regroup. Which place?
- explain: {n:,} - {step:,} = {n - step:,}.
- tablet: {n:,} - {step:,}

### pvm-t09
- category: round
- answer_type: number
- n: 10000-999999
- n_expert: 100000-9999999
- p: 3-5
- p_expert: 3-6
- rname: = "thousand" if p == 3 else "ten thousand" if p == 4 else "hundred thousand" if p == 5 else "million"
- question: Round {n:,} to the nearest {rname}.
- answer: (n + 10 ** p // 2) // 10 ** p * 10 ** p
- hint: Look at the digit just to the right of the {rname} place. 5 or more rounds UP. 4 or less stays the same.
- explain: The digit to the right of the {rname} place is {n // 10 ** (p - 1) % 10}, so {n:,} rounds to {(n + 10 ** p // 2) // 10 ** p * 10 ** p:,}.
- tablet: {n:,} is near ?

### pvm-t10
- category: number_name
- answer_type: number
- a: 1-9
- a_expert: 0-9
- b: 0-9
- c: 0-9
- d: 0-9
- e: 0-9
- f: 0-9
- g: 0-0
- g_expert: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- question: Write {words(n)} as a number.
- answer: n
- hint: Say it in groups. Write the part before "thousand" first, then the rest. A place with nothing in it needs a 0.
- explain: {words(n)} is {n:,}.
- tablet: Words to digits

### pvm-t11
- category: expanded_form
- answer_type: number
- a: 1-9
- b: 1-9
- c: 1-9
- d: 1-9
- e: 1-9
- f: 1-9
- n: = a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- question: What number is {a * 100000:,} + {b * 10000:,} + {c * 1000:,} + {d * 100:,} + {e * 10} + {f}?
- answer: n
- hint: Each part is a digit in its own place. Write the digits side by side.
- explain: Put the digits in their places: {a}, {b}, {c}, {d}, {e}, {f} makes {n:,}.
- tablet: Expanded form

### pvm-t12
- category: expanded_form
- answer_type: number
- expert_only: yes
- b: 1-9
- c: 1-9
- d: 1-9
- e: 1-9
- f: 1-9
- g: 1-9
- n: = g * 1000000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- question: What number is {g * 1000000:,} + {b * 10000:,} + {c * 1000:,} + {d * 100:,} + {e * 10} + {f}?
- answer: n
- hint: Write each digit in its own place. One place has nothing in it. What goes there?
- explain: The hundred thousands place is empty, so it holds a 0. That makes {n:,}.
- tablet: Expanded form

### pvm-t13
- category: expanded_form
- answer_type: number
- a: 1-9
- b: 1-9
- c: 1-9
- d: 1-9
- e: 1-9
- f: 1-9
- n: = a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- question: {n:,} = {a * 100000:,} + {b * 10000:,} + ___ + {d * 100:,} + {e * 10} + {f}. What number goes in the blank?
- answer: c * 1000
- hint: Which place is missing from the sum? Find that digit in {n:,}.
- explain: The digit in the thousands place of {n:,} is {c}, so the missing part is {c * 1000:,}.
- tablet: {n:,}

### pvm-t15
- category: expanded_form
- answer_type: number
- expert_only: yes
- a: 1-9
- b: 1-9
- c: 1-9
- d: 1-9
- e: 1-9
- f: 1-9
- g: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- p: 0-6
- pname: = "ones" if p == 0 else "tens" if p == 1 else "hundreds" if p == 2 else "thousands" if p == 3 else "ten thousands" if p == 4 else "hundred thousands" if p == 5 else "millions"
- question: {n:,} = {"___" if p == 6 else commas(g * 1000000)} + {"___" if p == 5 else commas(a * 100000)} + {"___" if p == 4 else commas(b * 10000)} + {"___" if p == 3 else commas(c * 1000)} + {"___" if p == 2 else commas(d * 100)} + {"___" if p == 1 else commas(e * 10)} + {"___" if p == 0 else commas(f)}. What number goes in the blank?
- answer: (n // 10 ** p % 10) * 10 ** p
- hint: Which place is missing from the sum? Find that digit in {n:,}.
- explain: The digit in the {pname} place of {n:,} is {n // 10 ** p % 10}, so the missing part is {(n // 10 ** p % 10) * 10 ** p:,}.
- tablet: {n:,}

### pvm-t14
- category: digit_in_place
- answer_type: yes_no
- a: 1-9
- a_expert: 0-9
- b: 0-9
- c: 0-9
- d: 0-9
- e: 0-9
- f: 0-9
- g: 0-0
- g_expert: 1-9
- n: = g * 1000000 + a * 100000 + b * 10000 + c * 1000 + d * 100 + e * 10 + f
- p: 0-5
- p_expert: 0-6
- pname: = "ones" if p == 0 else "tens" if p == 1 else "hundreds" if p == 2 else "thousands" if p == 3 else "ten thousands" if p == 4 else "hundred thousands" if p == 5 else "millions"
- real: = n // 10 ** p % 10
- right: 0-1
- guess: = real if right == 1 else (real + 3) % 10
- question: In {n:,}, is the digit in the {pname} place a {guess}?
- answer: guess == real
- hint: Count places from the right: ones, tens, hundreds, thousands...
- explain: The digit in the {pname} place of {n:,} is {real}, so the answer is {"yes" if guess == real else "no"}.
- tablet: {n:,}

### pvm-01
- category: ten_times
- answer_type: number
- question: How many thousands make 1,000,000?
- answer: 1000
- hint: 10 hundreds make 1 thousand. 10 thousands make 1 ten thousand. Keep going up to 1 million.
- explain: 1,000 thousands make 1 million, because 1,000 × 1,000 = 1,000,000.
- tablet: 1,000,000

### pvm-02
- category: ten_times
- answer_type: yes_no
- question: Is 500,000 ten times as much as 50,000?
- answer: yes
- hint: Multiply 50,000 by 10. What happens to the digits?
- explain: Yes. 50,000 × 10 = 500,000. The 5 moves one place to the left, and each place is worth 10 times the one before it.
- tablet: 50,000 to 500,000

### pvm-03
- category: digit_value
- answer_type: number
- question: What number is 6 hundred thousands?
- answer: 600000
- hint: 6 hundred thousands is 6 × 100,000.
- explain: 6 × 100,000 = 600,000.
- tablet: 6 × 100,000

### pvm-04
- category: ten_times
- answer_type: number
- expert_only: yes
- question: How many hundred thousands make 1 million?
- answer: 10
- hint: 100,000 × 10 = ?
- explain: 10 hundred thousands make 1 million, because 100,000 × 10 = 1,000,000.
- tablet: 1,000,000

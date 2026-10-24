# 4th Grade Math Problems: Factors and Multiples

- topic: factors
- mode: replace

Problem bank for a math game. Each problem has an `id`, `category`, `answer_type`, `question`, `answer`, and a `hint`. An optional `explain` line is the worked answer the game shows after the question is answered.

The game reads this file directly (see `banks.py` for the format), so new problems added here show up at the white Factors & Multiples dig sites. Problems marked `expert_only: yes` are for Expert rank only. `factors-templates.md` in this folder has problems with number slots that change every time.

## Answer types

- `number` — a single whole number
- `yes_no` — "yes" or "no"
- `prime_composite` — "prime", "composite", or "neither"
- `list` — a set of numbers, comma-separated; accept in any order
- `pairs` — a set of factor pairs written as "a × b"; accept in any order, and accept either order within a pair (2 × 10 or 10 × 2)

## Key ideas

- A **factor** of a number divides into it evenly, with no remainder. Factors of 12: 1, 2, 3, 4, 6, 12.
- A **multiple** of a number is what you get when you multiply it by a whole number. Multiples of 4: 4, 8, 12, 16, ...
- A **prime** number has exactly two factors: 1 and itself (7, 13, 29).
- A **composite** number has more than two factors (9, 21, 50).
- The number 1 is **neither** prime nor composite.

## Categories

- `factors_list` — list all factors of a number
- `factor_pairs` — list all factor pairs of a number
- `is_factor` — decide whether one number is a factor of another
- `multiples_list` — list multiples of a number
- `is_multiple` — decide whether one number is a multiple of another
- `prime_composite` — classify a number or find primes in a range
- `common` — common factors and common multiples
- `word_problem` — story problems using factors and multiples

---

## Problems

### fac-01
- category: factors_list
- answer_type: list
- question: List all the factors of 12.
- answer: 1, 2, 3, 4, 6, 12
- hint: Start with 1 × 12, then try 2, 3, 4, and so on.
- explain: 1 × 12, 2 × 6, and 3 × 4 all make 12. So the factors are 1, 2, 3, 4, 6, and 12.

### fac-02
- category: factors_list
- answer_type: list
- question: List all the factors of 18.
- answer: 1, 2, 3, 6, 9, 18
- hint: 18 is even, so 2 is a factor. What times 2 makes 18?
- explain: 1 × 18, 2 × 9, and 3 × 6 all make 18. So the factors are 1, 2, 3, 6, 9, and 18.

### fac-03
- category: factors_list
- answer_type: list
- question: List all the factors of 24.
- answer: 1, 2, 3, 4, 6, 8, 12, 24
- hint: 24 has 8 factors. Find the pairs that multiply to 24.
- explain: 1 × 24, 2 × 12, 3 × 8, and 4 × 6 all make 24. So the factors are 1, 2, 3, 4, 6, 8, 12, and 24.

### fac-04
- expert_only: yes
- category: factors_list
- answer_type: list
- question: List all the factors of 36.
- answer: 1, 2, 3, 4, 6, 9, 12, 18, 36
- hint: 6 × 6 = 36, so 6 only gets listed once.
- explain: 1 × 36, 2 × 18, 3 × 12, 4 × 9, and 6 × 6 all make 36. So the factors are 1, 2, 3, 4, 6, 9, 12, 18, and 36.

### fac-05
- expert_only: yes
- category: factors_list
- answer_type: list
- question: List all the factors of 45.
- answer: 1, 3, 5, 9, 15, 45
- hint: 45 is odd, so 2 is not a factor. It ends in 5, so 5 is.
- explain: 1 × 45, 3 × 15, and 5 × 9 all make 45. So the factors are 1, 3, 5, 9, 15, and 45.

### pair-01
- category: factor_pairs
- answer_type: pairs
- question: List all the factor pairs of 20.
- answer: 1 × 20, 2 × 10, 4 × 5
- hint: Start with 1 × 20 and work up. Is 3 a factor?
- explain: 1 × 20, 2 × 10, and 4 × 5 all make 20. 3 is not a factor, because 20 ÷ 3 leaves a remainder.

### pair-02
- category: factor_pairs
- answer_type: pairs
- question: List all the factor pairs of 30.
- answer: 1 × 30, 2 × 15, 3 × 10, 5 × 6
- hint: There are 4 pairs.
- explain: 1 × 30, 2 × 15, 3 × 10, and 5 × 6 all make 30. After 5 × 6 the pairs just flip around.

### pair-03
- expert_only: yes
- category: factor_pairs
- answer_type: pairs
- question: List all the factor pairs of 48.
- answer: 1 × 48, 2 × 24, 3 × 16, 4 × 12, 6 × 8
- hint: There are 5 pairs. Is 5 a factor of 48?
- explain: 1 × 48, 2 × 24, 3 × 16, 4 × 12, and 6 × 8 all make 48. 5 is not a factor, because 48 doesn't end in 0 or 5.

### isf-01
- category: is_factor
- answer_type: yes_no
- question: Is 7 a factor of 56?
- answer: yes
- hint: Does 7 times some number equal 56?
- explain: 7 × 8 = 56, so 7 goes into 56 evenly. Yes, 7 is a factor of 56.

### isf-02
- category: is_factor
- answer_type: yes_no
- question: Is 6 a factor of 40?
- answer: no
- hint: 6 × 6 = 36 and 6 × 7 = 42. Is 40 in the 6 times table?
- explain: 6 × 6 = 36 and 6 × 7 = 42. 40 falls in between, so 6 does NOT go into 40 evenly.

### isf-03
- category: is_factor
- answer_type: yes_no
- question: Is 9 a factor of 81?
- answer: yes
- hint: Think about 9 × 9.
- explain: 9 × 9 = 81, so yes, 9 is a factor of 81.

### mul-01
- category: multiples_list
- answer_type: list
- question: List the first five multiples of 6.
- answer: 6, 12, 18, 24, 30
- hint: Skip-count by 6, starting at 6.
- explain: 6 × 1 = 6, 6 × 2 = 12, 6 × 3 = 18, 6 × 4 = 24, 6 × 5 = 30.

### mul-02
- category: multiples_list
- answer_type: list
- question: List the first five multiples of 9.
- answer: 9, 18, 27, 36, 45
- hint: Skip-count by 9, starting at 9.
- explain: 9 × 1 = 9, 9 × 2 = 18, 9 × 3 = 27, 9 × 4 = 36, 9 × 5 = 45.

### mul-03
- expert_only: yes
- category: multiples_list
- answer_type: list
- question: List all the multiples of 7 between 20 and 50.
- answer: 21, 28, 35, 42, 49
- hint: 7 × 3 = 21 is the first one past 20.
- explain: 7 × 3 = 21, 7 × 4 = 28, 7 × 5 = 35, 7 × 6 = 42, 7 × 7 = 49. Next is 56, which is past 50.

### ism-01
- category: is_multiple
- answer_type: yes_no
- question: Is 63 a multiple of 7?
- answer: yes
- hint: What is 7 × 9?
- explain: 7 × 9 = 63, so yes, 63 is a multiple of 7.

### ism-02
- category: is_multiple
- answer_type: yes_no
- question: Is 52 a multiple of 3?
- answer: no
- hint: Add the digits: 5 + 2. Is that number in the 3 times table?
- explain: 5 + 2 = 7, and 7 is not in the 3 times table. 3 × 17 = 51 and 3 × 18 = 54, so 52 is NOT a multiple of 3.

### ism-03
- category: is_multiple
- answer_type: yes_no
- question: Is 85 a multiple of 5?
- answer: yes
- hint: Multiples of 5 end in 0 or 5.
- explain: 85 ends in 5, and 5 × 17 = 85. Yes, it's a multiple of 5.

### pc-01
- category: prime_composite
- answer_type: prime_composite
- question: Is 17 prime or composite?
- answer: prime
- hint: Can you find any factors besides 1 and 17?
- explain: 17 has only two factors, 1 and 17. So 17 is PRIME.

### pc-02
- category: prime_composite
- answer_type: prime_composite
- question: Is 21 prime or composite?
- answer: composite
- hint: Try the 3 times table.
- explain: 3 × 7 = 21, so 21 has more than two factors (1, 3, 7, 21). It is COMPOSITE.

### pc-03
- category: prime_composite
- answer_type: prime_composite
- question: Is 29 prime or composite?
- answer: prime
- hint: Try 2, 3, and 5. Do any of them divide 29 evenly?
- explain: Nothing but 1 and 29 goes into 29 evenly. So 29 is PRIME.

### pc-04
- expert_only: yes
- category: prime_composite
- answer_type: prime_composite
- question: Is 51 prime or composite?
- answer: composite
- hint: Add the digits: 5 + 1 = 6. What does that tell you about 3?
- explain: 5 + 1 = 6 is in the 3 times table, so 3 is a factor: 3 × 17 = 51. 51 is COMPOSITE.

### pc-05
- expert_only: yes
- category: prime_composite
- answer_type: list
- question: List all the prime numbers between 30 and 50.
- answer: 31, 37, 41, 43, 47
- hint: There are 5 of them. Skip even numbers and numbers ending in 5.
- explain: The primes are 31, 37, 41, 43, and 47. The other odd numbers have factors: 33 = 3 × 11, 39 = 3 × 13, 49 = 7 × 7.

### pc-06
- category: prime_composite
- answer_type: prime_composite
- question: Is 1 prime, composite, or neither?
- answer: neither
- hint: A prime number has exactly two factors. How many factors does 1 have?
- explain: 1 has only ONE factor (1 itself). Primes need exactly two factors, so 1 is NEITHER.

### com-01
- category: common
- answer_type: list
- question: List all the common factors of 12 and 18.
- answer: 1, 2, 3, 6
- hint: List the factors of each number, then find the ones on both lists.
- explain: Factors of 12: 1, 2, 3, 4, 6, 12. Factors of 18: 1, 2, 3, 6, 9, 18. Both lists have 1, 2, 3, and 6.

### com-02
- expert_only: yes
- category: common
- answer_type: list
- question: List the common multiples of 4 and 6 that are 30 or less.
- answer: 12, 24
- hint: List the multiples of each up to 30, then find the ones on both lists.
- explain: Multiples of 4: 4, 8, 12, 16, 20, 24, 28. Multiples of 6: 6, 12, 18, 24, 30. Both lists have 12 and 24.

### com-03
- category: common
- answer_type: number
- question: What is the smallest number that is a multiple of both 3 and 5?
- answer: 15
- hint: Skip-count by 5 and check which one is also in the 3 times table.
- explain: Skip-count by 5: 5, 10, 15. 15 = 3 × 5, so 15 is the first one in both times tables.

### word-01
- category: word_problem
- answer_type: list
- question: A teacher wants to arrange 24 chairs in equal rows with no chairs left over. Which of these row sizes work: 3, 5, 6, 7, 8?
- answer: 3, 6, 8
- hint: A row size works if it is a factor of 24.
- explain: 3 × 8 = 24, 6 × 4 = 24, and 8 × 3 = 24. 5 and 7 don't go into 24 evenly.

### word-02
- expert_only: yes
- category: word_problem
- answer_type: number
- question: Hot dogs come in packs of 8 and buns come in packs of 6. What is the smallest number of hot dogs you can buy so that you have exactly the same number of buns?
- answer: 24
- hint: Find the smallest number that is a multiple of both 8 and 6.
- explain: Multiples of 8: 8, 16, 24. Multiples of 6: 6, 12, 18, 24. 24 is the first one on both lists (3 packs of hot dogs, 4 packs of buns).

### word-03
- category: word_problem
- answer_type: yes_no
- question: Mia skip-counts by 4, starting at 4. Will she say the number 34?
- answer: no
- hint: Is 34 a multiple of 4? Check 4 × 8 and 4 × 9.
- explain: 4 × 8 = 32 and 4 × 9 = 36. Mia jumps from 32 to 36, so she never says 34.

### word-04
- expert_only: yes
- category: word_problem
- answer_type: list
- question: 36 cookies are shared equally with no cookies left over. Which group sizes from 2 to 10 could share them?
- answer: 2, 3, 4, 6, 9
- hint: The group size has to be a factor of 36.
- explain: 36 ÷ 2 = 18, 36 ÷ 3 = 12, 36 ÷ 4 = 9, 36 ÷ 6 = 6, 36 ÷ 9 = 4. The others leave cookies over.

---

## Notes for the game

- For `list` and `pairs` answers, compare as sets so order doesn't matter, and ignore extra spaces.
- For `pairs`, accept "x", "*", or "×" as the multiplication sign, and treat 4 × 5 and 5 × 4 as the same pair.
- For `yes_no`, accept "yes"/"no" and "y"/"n", case-insensitive.
- Feedback worth showing on a wrong answer: "Factors go into a number. Multiples come out of a number when you multiply it."

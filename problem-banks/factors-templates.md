# Factors & Multiples: Template Problems

- topic: factors

These problems have number slots, so they come out different every time. See `banks.py` for the full format. Because `factors.md` says `mode: replace`, these join its deck instead of mixing with a built-in generator.

## Problems

### fact-t01
- category: factors_list
- answer_type: list
- n: 12-40
- n_expert: 40-100
- where: len(factors(n)) <= 8
- where_expert: len(factors(n)) <= 12
- question: List all the factors of {n}.
- answer: factors(n)
- hint: Start with 1 × {n}, then try 2, 3, 4, and so on.
- explain: The factors of {n} are {factors(n)}.
- tablet: Factors of {n}

### fact-t02
- category: is_factor
- answer_type: yes_no
- f: 3-9
- f_expert: 6-12
- k: 4-9
- k_expert: 6-15
- extra: 0-1
- n: = f * k + extra * (f - 1)
- question: Is {f} a factor of {n}?
- answer: n % f == 0
- hint: Does {f} go into {n} evenly? Try {f} × {k}.
- explain: {n} ÷ {f} = {n // f} with {n % f} left over, so {f} is {"" if n % f == 0 else "not "}a factor of {n}.
- tablet: {n} ÷ {f} = ?

### fact-t03
- category: multiples_list
- answer_type: list
- n: 3-9
- n_expert: 6-15
- question: List the first five multiples of {n}.
- answer: multiples(n, 5)
- hint: Skip-count by {n}.
- explain: {n}, {n * 2}, {n * 3}, {n * 4}, {n * 5}.
- tablet: {n}, {n * 2}, ...

### fact-t04
- category: prime_composite
- answer_type: prime_composite
- n: 2-30
- n_expert: 20-80
- question: Is {n} prime, composite, or neither?
- answer: classify(n)
- hint: Count the factors of {n}. Prime numbers have exactly two.
- explain: The factors of {n} are {factors(n)}.
- tablet: {n} = ? × ?

### fact-t05
- category: factor_pairs
- answer_type: pairs
- n: 12-36
- n_expert: 36-100
- where: len(factors(n)) <= 8
- where_expert: len(factors(n)) <= 12
- question: List all the factor pairs of {n}.
- answer: factor_pairs(n)
- hint: Find the numbers that multiply to make {n}.
- tablet: ? × ? = {n}

### fact-t06
- category: common
- answer_type: list
- a: 6-16
- b: 6-16
- a_expert: 12-36
- b_expert: 12-36
- where: a != b and len(common_factors(a, b)) >= 2
- question: List all the common factors of {a} and {b}.
- answer: common_factors(a, b)
- hint: List the factors of each number, then find the ones on both lists.
- explain: Factors of {a}: {factors(a)}. Factors of {b}: {factors(b)}. The ones on both lists are {common_factors(a, b)}.
- tablet: {a} and {b}

### fact-t07
- category: word_problem
- answer_type: number
- n: 4-9
- n_expert: 6-12
- packs: 3-6
- packs_expert: 4-9
- total: = n * packs
- bump: 0-2
- other: = total + bump
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- question: Part A: {name} has {total} stickers and puts {n} on each page. How many pages does {name} fill?
- answer: packs
- hint: How many groups of {n} fit in {total}?
- explain: {total} ÷ {n} = {packs}, because {n} × {packs} = {total}.
- tablet: {total} ÷ {n} = ?
- question_b: Part B: {name} later has {other} stickers. Is {n} a factor of {other}?
- answer_type_b: yes_no
- answer_b: other % n == 0
- hint_b: {n} × {packs} = {total}. Is {other} a multiple of {n}?
- explain_b: {other} ÷ {n} = {other // n} with {other % n} left over, so {n} is {"" if other % n == 0 else "not "}a factor of {other}.

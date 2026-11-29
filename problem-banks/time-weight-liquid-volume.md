# Time, Weight & Liquid Volume

- topic_id: time_weight_volume
- name: Time, Weight & Liquid Volume
- color: mint
- tip: Big unit to small unit: MULTIPLY! 1 hr = 60 min, 1 min = 60 sec, 1 lb = 16 oz, 1 gal = 4 qt, 1 qt = 2 pt, 1 pt = 2 c.

A custom topic, off until a grown-up turns it on (Grown-ups, pick an explorer, TOPICS). It follows the family letter for this unit: converting hours to minutes, minutes to seconds and pounds to ounces by multiplying; the relationships among gallons, quarts, pints and cups; and adding and subtracting measurements by renaming a larger unit as a smaller one. Every problem converts from a larger unit to a smaller one, never the other way. See `banks.py` for the format.

Most problems are templates, so the numbers change every time. The fixed problems near the end are the letter's own kitchen and stopwatch questions.

## Conversion facts

| Larger unit | Smaller unit |
|---|---|
| 1 hour | 60 minutes |
| 1 minute | 60 seconds |
| 1 pound | 16 ounces |
| 1 gallon | 4 quarts |
| 1 quart | 2 pints |
| 1 pint | 2 cups |
| 1 quart | 4 cups |
| 1 gallon | 8 pints |
| 1 gallon | 16 cups |

## Categories

- `convert_time`: hours to minutes, minutes to seconds, mixed units to the smaller unit
- `convert_weight`: pounds to ounces, mixed pounds and ounces to ounces
- `convert_volume`: gallons, quarts and pints to smaller liquid units
- `conversion_table`: fill in a whole conversion table as a list
- `compare`: yes or no, after converting both amounts to the same unit
- `add_subtract_time`: stopwatch stories, adding and subtracting minutes and seconds or hours and minutes
- `add_subtract_weight`: adding and subtracting pounds and ounces
- `add_subtract_volume`: pouring and mixing liquids

## Problems

### twv-t01
- category: convert_time
- answer_type: number
- h: 2-9
- h_expert: 10-24
- question: How many minutes are in {h} hours?
- answer: h * 60
- hint: 1 hour = 60 minutes. Multiply {h} × 60.
- explain: {h} × 60 = {h * 60}, so {h} hours = {h * 60:,} minutes.
- tablet: {h} × 60 = ?

### twv-t02
- category: convert_time
- answer_type: number
- m: 2-9
- m_expert: 10-30
- question: How many seconds are in {m} minutes?
- answer: m * 60
- hint: 1 minute = 60 seconds. Multiply {m} × 60.
- explain: {m} × 60 = {m * 60}, so {m} minutes = {m * 60:,} seconds.
- tablet: {m} × 60 = ?

### twv-t03
- category: convert_time
- answer_type: number
- h: 1-4
- h_expert: 2-10
- k: 1-11
- mins: = k * 5
- mins_expert: = k * 5 - 1
- question: How many minutes are in {h} {"hour" if h == 1 else "hours"} {mins} minutes?
- answer: h * 60 + mins
- hint: First change {h} {"hour" if h == 1 else "hours"} to minutes. Then add the {mins} extra minutes.
- explain: {h} × 60 = {h * 60}, and {h * 60} + {mins} = {h * 60 + mins}.
- tablet: {h} × 60 + {mins} = ?

### twv-t04
- category: convert_time
- answer_type: number
- m: 1-5
- m_expert: 3-15
- s: 5-55
- s_expert: 1-59
- where: s % 5 == 0
- where_expert: s % 5 != 0
- question: How many seconds are in {m} {"minute" if m == 1 else "minutes"} {s} seconds?
- answer: m * 60 + s
- hint: First change {m} {"minute" if m == 1 else "minutes"} to seconds. Then add the {s} extra seconds.
- explain: {m} × 60 = {m * 60}, and {m * 60} + {s} = {m * 60 + s}.
- tablet: {m} × 60 + {s} = ?

### twv-t05
- category: convert_weight
- answer_type: number
- p: 2-9
- p_expert: 10-25
- question: How many ounces are in {p} pounds?
- answer: p * 16
- hint: 1 pound = 16 ounces. Multiply {p} × 16. Try {p} × 10 plus {p} × 6.
- explain: {p} × 16 = {p * 16}, so {p} pounds = {p * 16} ounces.
- tablet: {p} × 16 = ?

### twv-t06
- category: convert_weight
- answer_type: number
- p: 1-5
- p_expert: 4-12
- o: 1-15
- question: How many ounces are in {p} {"pound" if p == 1 else "pounds"} {o} {"ounce" if o == 1 else "ounces"}?
- answer: p * 16 + o
- hint: First change {p} {"pound" if p == 1 else "pounds"} to ounces. Then add the {o} extra {"ounce" if o == 1 else "ounces"}.
- explain: {p} × 16 = {p * 16}, and {p * 16} + {o} = {p * 16 + o}.
- tablet: {p} × 16 + {o} = ?

### twv-t07
- category: convert_weight
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- pet: puppy | kitten | bunny | baby goat
- p: 2-9
- p_expert: 8-20
- o: 1-15
- question: {name}'s {pet} weighs {p} pounds {o} {"ounce" if o == 1 else "ounces"}. How many ounces does the {pet} weigh?
- answer: p * 16 + o
- hint: Each pound is 16 ounces. Change the pounds to ounces, then add {o}.
- explain: {p} × 16 = {p * 16}, and {p * 16} + {o} = {p * 16 + o} ounces.
- tablet: {p} × 16 + {o} = ?

### twv-t08
- category: convert_volume
- answer_type: number
- g: 2-9
- g_expert: 10-25
- question: How many quarts are in {g} gallons?
- answer: g * 4
- hint: 1 gallon = 4 quarts. Multiply {g} × 4.
- explain: {g} × 4 = {g * 4}, so {g} gallons = {g * 4} quarts.
- tablet: {g} × 4 = ?

### twv-t09
- category: convert_volume
- answer_type: number
- q: 2-9
- q_expert: 10-30
- question: How many pints are in {q} quarts?
- answer: q * 2
- hint: 1 quart = 2 pints. Multiply {q} × 2.
- explain: {q} × 2 = {q * 2}, so {q} quarts = {q * 2} pints.
- tablet: {q} × 2 = ?

### twv-t10
- category: convert_volume
- answer_type: number
- p: 2-9
- p_expert: 10-40
- question: How many cups are in {p} pints?
- answer: p * 2
- hint: 1 pint = 2 cups. Multiply {p} × 2.
- explain: {p} × 2 = {p * 2}, so {p} pints = {p * 2} cups.
- tablet: {p} × 2 = ?

### twv-t11
- category: convert_volume
- answer_type: number
- q: 2-9
- q_expert: 10-20
- question: How many cups are in {q} quarts?
- answer: q * 4
- hint: 1 quart = 2 pints, and each pint = 2 cups. So 1 quart = 4 cups.
- explain: {q} × 4 = {q * 4}, so {q} quarts = {q * 4} cups.
- tablet: {q} × 4 = ?

### twv-t12
- category: convert_volume
- answer_type: number
- g: 2-5
- g_expert: 4-12
- question: How many pints are in {g} gallons?
- answer: g * 8
- hint: 1 gallon = 4 quarts, and each quart = 2 pints. So 1 gallon = 8 pints.
- explain: {g} × 8 = {g * 8}, so {g} gallons = {g * 8} pints.
- tablet: {g} × 8 = ?

### twv-t13
- category: convert_volume
- answer_type: number
- g: 1-4
- g_expert: 3-10
- question: How many cups are in {g} gallons?
- answer: g * 16
- hint: 1 gallon = 4 quarts = 8 pints = 16 cups. Multiply {g} × 16.
- explain: {g} × 16 = {g * 16}, so {g} gallons = {g * 16} cups.
- tablet: {g} × 16 = ?

### twv-t14
- category: conversion_table
- answer_type: list
- k: 1-6
- s: 1-1
- s_expert: 3-9
- big: = "hours" if k == 1 else "minutes" if k == 2 else "pounds" if k == 3 else "gallons" if k == 4 else "quarts" if k == 5 else "pints"
- small: = "minutes" if k == 1 else "seconds" if k == 2 else "ounces" if k == 3 else "quarts" if k == 4 else "pints" if k == 5 else "cups"
- one: = "hour" if k == 1 else "minute" if k == 2 else "pound" if k == 3 else "gallon" if k == 4 else "quart" if k == 5 else "pint"
- rate: = 60 if k <= 2 else 16 if k == 3 else 4 if k == 4 else 2
- question: Fill in the table. How many {small} are in {s}, {s + 1}, {s + 2}, and {s + 3} {big}?
- answer: [rate * s, rate * (s + 1), rate * (s + 2), rate * (s + 3)]
- hint: 1 {one} = {rate} {small}. Multiply each number of {big} by {rate}.
- explain: {s} × {rate} = {rate * s}, {s + 1} × {rate} = {rate * (s + 1)}, {s + 2} × {rate} = {rate * (s + 2)}, {s + 3} × {rate} = {rate * (s + 3)}.
- tablet: 1 {one} = {rate} {small}

### twv-t15
- category: compare
- answer_type: yes_no
- q: 2-6
- q_expert: 4-12
- c: 4-26
- c_expert: 10-50
- where: c != q * 4
- question: Is {q} quarts more than {c} cups?
- answer: q * 4 > c
- hint: Change the quarts to cups first. 1 quart = 4 cups.
- explain: {q} quarts = {q * 4} cups, and {q * 4} is {"more" if q * 4 > c else "less"} than {c}.
- tablet: {q} qt = ? c

### twv-t16
- category: compare
- answer_type: yes_no
- p: 1-5
- p_expert: 3-12
- o: 10-90
- o_expert: 40-200
- where: o != p * 16
- question: Does a {p}-pound bag of rice weigh more than {o} ounces?
- answer: p * 16 > o
- hint: Change the pounds to ounces first. 1 pound = 16 ounces.
- explain: {p} pounds = {p * 16} ounces, and {p * 16} is {"more" if p * 16 > o else "less"} than {o}.
- tablet: {p} lb = ? oz

### twv-t17
- category: compare
- answer_type: yes_no
- m: 2-6
- m_expert: 5-15
- s: 100-400
- s_expert: 250-950
- where: s != m * 60
- question: Is {m} minutes longer than {s} seconds?
- answer: m * 60 > s
- hint: Change the minutes to seconds first. 1 minute = 60 seconds.
- explain: {m} minutes = {m * 60} seconds, and {m * 60} is {"more" if m * 60 > s else "less"} than {s}.
- tablet: {m} min = ? sec

### twv-t18
- category: add_subtract_time
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- a: 60-240
- a_expert: 150-500
- b: 120-480
- b_expert: 300-900
- question: {name} timed two jobs with a stopwatch. Getting dressed took {a} seconds. Eating breakfast took {b} seconds. How many seconds did both jobs take altogether?
- answer: a + b
- hint: Altogether means add. {a} + {b} = ?
- explain: {a} + {b} = {a + b} seconds.
- tablet: {a} + {b} = ?

### twv-t19
- category: add_subtract_time
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- a: 60-240
- a_expert: 150-500
- b: 120-480
- b_expert: 300-900
- where: a != b
- big: = max(a, b)
- little: = min(a, b)
- job_big: = "eating breakfast" if b > a else "getting dressed"
- job_little: = "getting dressed" if b > a else "eating breakfast"
- question: Getting dressed took {name} {a} seconds. Eating breakfast took {b} seconds. How many seconds longer did {job_big} take than {job_little}?
- answer: big - little
- hint: How much longer means subtract. {big} − {little} = ?
- explain: {big} − {little} = {big - little} seconds longer.
- tablet: {big} − {little} = ?

### twv-t20
- category: add_subtract_time
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- m1: 1-4
- s1: 5-55
- m2: 2-6
- s2: 5-55
- s1_expert: 1-59
- s2_expert: 1-59
- where: s1 % 5 == 0 and s2 % 5 == 0
- where_expert: s1 + s2 > 60
- question: Part A: {name} took {m1} {"minute" if m1 == 1 else "minutes"} {s1} seconds to get dressed. How many seconds is that?
- answer: m1 * 60 + s1
- hint: Change {m1} {"minute" if m1 == 1 else "minutes"} to seconds, then add {s1}.
- explain: {m1} × 60 = {m1 * 60}, and {m1 * 60} + {s1} = {m1 * 60 + s1} seconds.
- tablet: {m1} × 60 + {s1} = ?
- question_b: Part B: Then {name} took {m2} minutes {s2} seconds to eat breakfast. How many seconds did getting dressed and eating breakfast take altogether?
- answer_b: m1 * 60 + s1 + m2 * 60 + s2
- hint_b: Change breakfast to seconds too: {m2} × 60 + {s2}. Then add it to {m1 * 60 + s1}.
- explain_b: Breakfast took {m2 * 60 + s2} seconds, and {m1 * 60 + s1} + {m2 * 60 + s2} = {m1 * 60 + s1 + m2 * 60 + s2} seconds.
- tablet_b: {m1 * 60 + s1} + {m2 * 60 + s2} = ?

### twv-t21
- category: add_subtract_time
- answer_type: number
- song: = "song" if m < 4 else "video"
- m: 2-4
- m_expert: 3-8
- s: 10-50
- s_expert: 1-59
- heard: 30-150
- heard_expert: 100-400
- where: s % 10 == 0 and heard % 5 == 0 and heard < m * 60 + s
- where_expert: heard < m * 60 + s
- question: A {song} is {m} minutes {s} seconds long. You have watched or listened to {heard} seconds of it. How many seconds are left?
- answer: m * 60 + s - heard
- hint: Change the whole {song} to seconds first: {m} × 60 + {s}. Then subtract {heard}.
- explain: The {song} is {m * 60 + s} seconds long, and {m * 60 + s} − {heard} = {m * 60 + s - heard} seconds left.
- tablet: {m * 60 + s} − {heard} = ?

### twv-t22
- category: add_subtract_time
- answer_type: number
- activity: Soccer practice | A piano lesson | Swim class | A field trip
- h: 1-1
- h_expert: 2-4
- k: 1-9
- mins: = k * 5
- mins_expert: = k * 5 + 2
- w: 10-40
- w_expert: 15-55
- where: w % 5 == 0
- question: {activity} lasts {h} hour {mins} minutes. The first {w} minutes are a warm-up. How many minutes are left after the warm-up?
- question_expert: {activity} lasts {h} hours {mins} minutes. The first {w} minutes are a warm-up. How many minutes are left after the warm-up?
- answer: h * 60 + mins - w
- hint: Change {h} hour {mins} minutes to minutes. Then subtract {w}.
- hint_expert: Change {h} hours {mins} minutes to minutes. Then subtract {w}.
- explain: {h} × 60 + {mins} = {h * 60 + mins} minutes, and {h * 60 + mins} − {w} = {h * 60 + mins - w} minutes.
- tablet: {h * 60 + mins} − {w} = ?

### twv-t23
- category: add_subtract_time
- answer_type: number
- h1: 1-3
- h2: 1-3
- h1_expert: 2-8
- h2_expert: 2-8
- k1: 3-11
- k2: 3-11
- m1: = k1 * 5
- m2: = k2 * 5
- m1_expert: = k1 * 5 + 1
- m2_expert: = k2 * 5 + 3
- where: m1 + m2 >= 60
- question: Part A: Add {h1} hr {m1} min + {h2} hr {m2} min. How many hours are in the answer?
- answer: h1 + h2 + (m1 + m2) // 60
- hint: Add the minutes first: {m1} + {m2} = {m1 + m2}. That is 60 or more, so rename 60 minutes as 1 more hour.
- explain: {m1 + m2} minutes = 1 hour {m1 + m2 - 60} minutes, so the total is {h1 + h2 + 1} hours {m1 + m2 - 60} minutes.
- tablet: {h1} hr {m1} min + {h2} hr {m2} min
- question_b: Part B: {h1} hr {m1} min + {h2} hr {m2} min = {h1 + h2 + 1} hr ___ min. How many minutes?
- answer_b: (m1 + m2) % 60
- hint_b: {m1} + {m2} = {m1 + m2} minutes. Take away the 60 minutes that became an hour.
- explain_b: {m1 + m2} − 60 = {m1 + m2 - 60}, so the answer is {h1 + h2 + 1} hr {m1 + m2 - 60} min.
- tablet_b: {m1 + m2} − 60 = ?

### twv-t24
- category: add_subtract_time
- answer_type: number
- h1: 4-5
- h1_expert: 5-9
- h2: 1-2
- h2_expert: 1-4
- k1: 0-5
- k2: 6-11
- m1: = k1 * 5
- m2: = k2 * 5
- m1_expert: = k1 * 5 + 2
- m2_expert: = k2 * 5 + 4
- question: Part A: Subtract {h1} hr {m1} min − {h2} hr {m2} min. You can't take {m2} minutes from {m1} minutes, so rename 1 hour as 60 minutes. {h1} hr {m1} min = {h1 - 1} hr ___ min.
- answer: m1 + 60
- hint: Take 1 hour away from {h1} hours and add 60 minutes to {m1} minutes.
- explain: {m1} + 60 = {m1 + 60}, so {h1} hr {m1} min = {h1 - 1} hr {m1 + 60} min.
- tablet: {h1} hr {m1} min = {h1 - 1} hr ? min
- question_b: Part B: {h1 - 1} hr {m1 + 60} min − {h2} hr {m2} min = {h1 - 1 - h2} hr ___ min. How many minutes?
- answer_b: m1 + 60 - m2
- hint_b: Subtract the minutes: {m1 + 60} − {m2}.
- explain_b: {m1 + 60} − {m2} = {m1 + 60 - m2}, so the answer is {h1 - 1 - h2} hr {m1 + 60 - m2} min.
- tablet_b: {m1 + 60} − {m2} = ?

### twv-t25
- category: add_subtract_time
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- per: 10-30
- per_expert: 15-45
- d: 3-5
- d_expert: 4-7
- where: per % 5 == 0
- question: Part A: {name} reads for {per} minutes each day for {d} days. How many minutes does {name} read in all?
- answer: per * d
- hint: {d} days of {per} minutes each: multiply {d} × {per}.
- explain: {d} × {per} = {per * d} minutes.
- tablet: {d} × {per} = ?
- question_b: Part B: Is {per * d} minutes more than 2 hours?
- answer_type_b: yes_no
- answer_b: per * d > 120
- hint_b: Change 2 hours to minutes: 2 × 60 = 120.
- explain_b: 2 hours = 120 minutes, and {per * d} is {"more than" if per * d > 120 else "not more than"} 120.
- tablet_b: 2 × 60 = ?

### twv-t26
- category: add_subtract_weight
- answer_type: number
- p1: 1-4
- p2: 1-4
- p1_expert: 2-10
- p2_expert: 2-10
- o1: 4-15
- o2: 4-15
- where: o1 + o2 >= 16
- question: Part A: Add {p1} lb {o1} oz + {p2} lb {o2} oz. How many pounds are in the answer?
- answer: p1 + p2 + (o1 + o2) // 16
- hint: Add the ounces first: {o1} + {o2} = {o1 + o2}. That is 16 or more, so rename 16 ounces as 1 more pound.
- explain: {o1 + o2} ounces = 1 pound {o1 + o2 - 16} ounces, so the total is {p1 + p2 + 1} pounds {o1 + o2 - 16} ounces.
- tablet: {p1} lb {o1} oz + {p2} lb {o2} oz
- question_b: Part B: {p1} lb {o1} oz + {p2} lb {o2} oz = {p1 + p2 + 1} lb ___ oz. How many ounces?
- answer_b: (o1 + o2) % 16
- hint_b: {o1} + {o2} = {o1 + o2} ounces. Take away the 16 ounces that became a pound.
- explain_b: {o1 + o2} − 16 = {o1 + o2 - 16}, so the answer is {p1 + p2 + 1} lb {o1 + o2 - 16} oz.
- tablet_b: {o1 + o2} − 16 = ?

### twv-t27
- category: add_subtract_weight
- answer_type: number
- p1: 4-6
- p1_expert: 5-12
- p2: 1-2
- p2_expert: 1-4
- o1: 2-7
- o2: 8-15
- question: Part A: Subtract {p1} lb {o1} oz − {p2} lb {o2} oz. You can't take {o2} ounces from {o1} ounces, so rename 1 pound as 16 ounces. {p1} lb {o1} oz = {p1 - 1} lb ___ oz.
- answer: o1 + 16
- hint: Take 1 pound away from {p1} pounds and add 16 ounces to {o1} ounces.
- explain: {o1} + 16 = {o1 + 16}, so {p1} lb {o1} oz = {p1 - 1} lb {o1 + 16} oz.
- tablet: {p1} lb {o1} oz = {p1 - 1} lb ? oz
- question_b: Part B: {p1 - 1} lb {o1 + 16} oz − {p2} lb {o2} oz = {p1 - 1 - p2} lb ___ oz. How many ounces?
- answer_b: o1 + 16 - o2
- hint_b: Subtract the ounces: {o1 + 16} − {o2}.
- explain_b: {o1 + 16} − {o2} = {o1 + 16 - o2}, so the answer is {p1 - 1 - p2} lb {o1 + 16 - o2} oz.
- tablet_b: {o1 + 16} − {o2} = ?

### twv-t28
- category: add_subtract_weight
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- food: apples | grapes | strawberries | carrots
- p: 2-4
- p_expert: 3-8
- eat: 5-20
- eat_expert: 10-60
- where: eat < p * 16
- question: {name} buys a {p}-pound bag of {food}. The family eats {eat} ounces of them. How many ounces of {food} are left?
- answer: p * 16 - eat
- hint: Change {p} pounds to ounces first: {p} × 16. Then subtract {eat}.
- explain: {p} × 16 = {p * 16} ounces, and {p * 16} − {eat} = {p * 16 - eat} ounces left.
- tablet: {p * 16} − {eat} = ?

### twv-t29
- category: add_subtract_weight
- answer_type: number
- n: 2-5
- n_expert: 4-9
- o: 4-12
- o_expert: 6-15
- question: Each book weighs {o} ounces. How many ounces does a stack of {n} books weigh?
- answer: n * o
- hint: Multiply {n} × {o} to find the total ounces. Then compare it to 16 ounces.
- explain: {n} × {o} = {n * o} ounces. 1 pound is 16 ounces, so the stack is {"heavier than" if n * o > 16 else "exactly" if n * o == 16 else "lighter than"} 1 pound.
- tablet: {n} × {o} = ?

### twv-t30
- category: add_subtract_volume
- answer_type: number
- drink: milk | apple juice | orange juice | lemonade
- c: 2-15
- question: You have a full gallon of {drink}. You pour out {c} cups. How many cups of {drink} are left?
- answer: 16 - c
- hint: A full gallon is 16 cups. Subtract the {c} cups you poured out.
- explain: 16 − {c} = {16 - c} cups left.
- tablet: 16 − {c} = ?

### twv-t31
- category: add_subtract_volume
- answer_type: number
- drink: milk | apple juice | orange juice | lemonade
- g: 2-4
- g_expert: 3-6
- c: 5-30
- c_expert: 10-70
- where: c < g * 16
- question: You have {g} full gallons of {drink}. You pour out {c} cups. How many cups of {drink} are left?
- answer: g * 16 - c
- hint: Each gallon is 16 cups. Change {g} gallons to cups, then subtract {c}.
- explain: {g} × 16 = {g * 16} cups, and {g * 16} − {c} = {g * 16 - c} cups left.
- tablet: {g * 16} − {c} = ?

### twv-t32
- category: add_subtract_volume
- answer_type: number
- juice1: orange juice | apple juice | grape juice
- juice2: cranberry juice | lemonade | pineapple juice
- q: 1-3
- q_expert: 2-6
- p: 1-3
- p_expert: 2-7
- question: You pour {q} {"quart" if q == 1 else "quarts"} of {juice1} and {p} {"pint" if p == 1 else "pints"} of {juice2} into a big bowl. How many cups of juice are in the bowl altogether?
- answer: q * 4 + p * 2
- hint: Change both to cups. 1 quart = 4 cups. 1 pint = 2 cups. Then add.
- explain: {q} {"quart" if q == 1 else "quarts"} = {q * 4} cups and {p} {"pint" if p == 1 else "pints"} = {p * 2} cups. {q * 4} + {p * 2} = {q * 4 + p * 2} cups.
- tablet: {q * 4} + {p * 2} = ?

### twv-t33
- category: add_subtract_volume
- answer_type: number
- g: 1-1
- g_expert: 2-3
- q: 2-3
- p: 2-3
- c: 2-3
- question: A punch recipe uses {g} gallon of water, {q} quarts of juice, {p} pints of lemonade, and {c} cups of soda. How many cups of punch does it make?
- question_expert: A punch recipe uses {g} gallons of water, {q} quarts of juice, {p} pints of lemonade, and {c} cups of soda. How many cups of punch does it make?
- answer: g * 16 + q * 4 + p * 2 + c
- hint: Change everything to cups: 1 gallon = 16 cups, 1 quart = 4 cups, 1 pint = 2 cups. Then add.
- explain: {g * 16} + {q * 4} + {p * 2} + {c} = {g * 16 + q * 4 + p * 2 + c} cups.
- tablet: {g * 16} + {q * 4} + {p * 2} + {c} = ?

### twv-t34
- category: add_subtract_volume
- answer_type: number
- name: Mia | Jayla | Mateo | Priya | Sam | Leo | Ava | Kai
- q: 2-5
- q_expert: 4-10
- question: {name} fills a pitcher with {q} quarts of lemonade. How many 1-cup glasses can {name} fill?
- answer: q * 4
- hint: Each quart is 4 cups. Multiply {q} × 4.
- explain: {q} × 4 = {q * 4} cups, so {name} can fill {q * 4} glasses.
- tablet: {q} × 4 = ?

### twv-t35
- category: add_subtract_volume
- answer_type: number
- drink: milk | orange juice | water
- q: 2-3
- q_expert: 3-8
- c: 2-7
- c_expert: 3-25
- where: c < q * 4
- question: A carton holds {q} quarts of {drink}. You drink {c} cups. How many cups are left in the carton?
- answer: q * 4 - c
- hint: Change {q} quarts to cups first: {q} × 4. Then subtract {c}.
- explain: {q} × 4 = {q * 4} cups, and {q * 4} − {c} = {q * 4 - c} cups left.
- tablet: {q * 4} − {c} = ?

### twv-f01
- category: add_subtract_volume
- answer_type: number
- question: If we pour 3 cups out of a full gallon of milk, how many cups will we have left?
- answer: 13
- hint: A full gallon is 16 cups. Subtract the 3 cups.
- explain: 1 gallon = 16 cups, and 16 − 3 = 13 cups.
- tablet: 16 − 3 = ?

### twv-f02
- category: add_subtract_volume
- answer_type: number
- question: We pour 1 quart of orange juice and then 1 pint of cranberry juice into a container. How many cups of juice are in the container altogether?
- answer: 6
- hint: 1 quart = 4 cups. 1 pint = 2 cups. Add them.
- explain: 4 cups + 2 cups = 6 cups.
- tablet: 4 + 2 = ?

### twv-f03
- category: convert_volume
- answer_type: number
- question: Part A: A full gallon of milk is 4 quarts. Each quart is 4 cups. How many cups are in the gallon?
- answer: 16
- hint: Multiply 4 quarts × 4 cups.
- explain: 4 × 4 = 16 cups.
- tablet: 4 × 4 = ?
- question_b: Part B: A half gallon of milk holds half as much. How many cups is that?
- answer_b: 8
- hint_b: Half of 16 is ___.
- explain_b: 16 ÷ 2 = 8 cups. A half gallon is 2 quarts, and 2 × 4 = 8 too.
- tablet_b: 16 ÷ 2 = ?

### twv-f04
- category: convert_volume
- answer_type: number
- question: Part A: How many cups are in a full pint of cream?
- answer: 2
- hint: 1 pint = ___ cups.
- explain: 1 pint = 2 cups.
- tablet: 1 pt = ? c
- question_b: Part B: How many cups are in a full quart of juice?
- answer_b: 4
- hint_b: 1 quart = 2 pints, and each pint is 2 cups.
- explain_b: 2 × 2 = 4 cups.
- tablet_b: 1 qt = ? c

### twv-f05
- category: compare
- answer_type: yes_no
- question: Does a full quart of milk hold more than 3 cups?
- answer: yes
- hint: How many cups are in 1 quart?
- explain: 1 quart = 4 cups, and 4 is more than 3.
- tablet: 1 qt = ? c

### twv-f06
- category: compare
- answer_type: yes_no
- question: Are 5 pints the same as 10 cups?
- answer: yes
- hint: 1 pint = 2 cups. What is 5 × 2?
- explain: 5 × 2 = 10, so 5 pints = 10 cups.
- tablet: 5 × 2 = ?

### twv-f07
- category: add_subtract_time
- answer_type: number
- question: Getting dressed took 2 minutes 15 seconds. Eating breakfast took 6 minutes 40 seconds. How many seconds longer did breakfast take?
- answer: 265
- hint: Change both times to seconds first. 2 × 60 + 15 = ? and 6 × 60 + 40 = ?
- explain: Dressing took 135 seconds and breakfast took 400 seconds. 400 − 135 = 265 seconds longer.
- tablet: 400 − 135 = ?

### twv-f08
- category: add_subtract_time
- answer_type: number
- question: Brushing teeth takes 2 minutes. Washing your face takes 45 seconds. How many seconds do both take altogether?
- answer: 165
- hint: Change 2 minutes to seconds: 2 × 60. Then add 45.
- explain: 2 minutes = 120 seconds, and 120 + 45 = 165 seconds.
- tablet: 120 + 45 = ?

### twv-f09
- category: convert_time
- answer_type: yes_no
- question: The school day is 7 hours long. Is that more than 400 minutes?
- answer: yes
- hint: Change 7 hours to minutes: 7 × 60.
- explain: 7 × 60 = 420 minutes, and 420 is more than 400.
- tablet: 7 × 60 = ?

### twv-f10
- category: add_subtract_weight
- answer_type: number
- question: A watermelon weighs 9 pounds. Dad cuts off a piece that weighs 1 pound 4 ounces. How many ounces of watermelon are left?
- answer: 124
- hint: Change both to ounces. 9 × 16 = ? and 1 pound 4 ounces = 16 + 4.
- explain: 9 × 16 = 144 ounces and the piece is 20 ounces. 144 − 20 = 124 ounces.
- tablet: 144 − 20 = ?

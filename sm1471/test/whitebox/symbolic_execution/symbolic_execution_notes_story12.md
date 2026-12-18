# Symbolic execution notes: PlagiarismDetector (Story 12)

Symbols: s, t = the two code strings. N(x) = x with "#..." comments removed to line end,
all whitespace removed and lower-cased. r = SequenceMatcher ratio of N(s) and N(t).

## calculate_similarity: symbolic execution tree

```
calculate_similarity(s, t)
 |
 N(s) == "" and N(t) == "" ?   -- True --> PATH 1: 100.0
 | False
 N(s) == "" or N(t) == "" ?    -- True --> PATH 2: 0.0
 | False
 PATH 3: round(r * 100, 2)
```

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| 1 | N(s) == "" and N(t) == "" | s = "# a", t = "   " | 100.0 |
| 2a | N(s) == "" and N(t) != "" | s = "", t = "x" | 0.0 |
| 2b | N(s) != "" and N(t) == "" | s = "x", t = "" | 0.0 |
| 3 | N(s) != "" and N(t) != "" | s = "abcde", t = "abcdx" | 80.0 |

## check_plagiarism: symbolic execution tree

The loop runs once per entry in the dictionary, so paths depend on how many
entries there are (k) and on whether each similarity is >= 80.

| Path | Path condition | Solved input | Result |
|------|----------------|--------------|--------|
| C1 | k = 0 | existing = {} | [] |
| C2 | k = 1 and similarity >= 80 | "abcde" vs "abcdx" | one item, detected True |
| C3 | k = 1 and similarity < 80 | "abcde" vs "abcxx" | one item, detected False |
| C4 | k = 2, one of each | "abcde" vs {"abcde", "zzzzz"} | [True, False] |

## normalize_code

It has no branches. Every input follows one path: remove comments, remove
whitespace, lower-case. The tests check each of the three steps on its own.

## Concolic testing (run order)

1. Run 1, concrete input ("ab", "ab"): path 3. Recorded conditions: N(s) != "" and N(t) != "".
2. Negate "N(t) == ''": solver gives t = "": path 2b.
3. Negate "N(s) == ''": solver gives s = "": path 2a.
4. Negate "not both empty": s = "", t = "": path 1.
5. In check_plagiarism, run 1 gives similarity 100 (>= 80). Negating
   "similarity >= 80" needs a pair with ratio < 0.8, for example "abcde" and "abcxx": path C3.

Every generated input is a test in `test_plagiarism_symbolic_execution.py`.

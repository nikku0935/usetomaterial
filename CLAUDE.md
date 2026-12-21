# Project rules

Every numeric fact in this repository carries a `conf` label and a
`note` saying where it came from:

  high — checked this session against a primary source or an API
  med  — a review or search result, not primary
  low  — prior knowledge, UNVERIFIED. A hypothesis, not a finding.

Never write a bare number. A missing number I can see is safe; a
guessed number I cannot see is not.

Never store a performance value without the process that achieved it.
Never store a sequence position without checking it against the
sequence. A partial match is worse than no match and must abort.

Write the test before the code. When a later stage overturns an
earlier one, rewrite the old test and leave a comment saying what it
used to assert and why that changed.
MD

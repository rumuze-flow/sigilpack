# README check

Use when a repository is about to be read by someone who has never seen it. Do not use it to grade the writing, and do not use it on a README that is only a licence notice.

1. Run `python3 scripts/readme_check.py README.md`.
2. Read the missing list it prints. Each name is a section a stranger looks for before running anything.
3. Add the missing sections, then run it again.

Exit: the command exits 0 and prints `README ok`. Exit 1 means sections are missing and the list is printed; exit 2 means the file is not there, which is a path to fix rather than a README to write.

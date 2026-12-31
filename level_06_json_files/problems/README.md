# Level 6 in small problems

Same skills as the lab, one small step at a time. Each file has the problem at the top, a place for your code, and
its own tests.

1. Open a file, such as `p1_log_tampering.py`.
2. Read the problem and the examples.
3. Write your code where it says `# Write your code here`.
4. Save, then run the file from the main course folder:

       python3 level_06_json_files/problems/p1_log_tampering.py

You see **Accepted**, or the first input that went wrong, with your output and the expected one.

| # | Problem | Difficulty | Used in the lab for |
|---|---|---|---|
| 1 | Log tampering | Easy | `check_event`, rule 1 |
| 2 | Login without MFA | Easy | `check_event`, rule 2 |
| 3 | Login without MFA, from a real event | Medium | `check_event`, rule 2 |
| 4 | Admin rights given | Medium | `check_event`, rule 3 |
| 5 | Key for someone else | Medium | `check_event`, rule 4 |
| 6 | Findings to text | Medium | `save_findings` |

When all six are accepted, you have everything that the lab needs. Move the same checks into `check_event` in `lab.py`.

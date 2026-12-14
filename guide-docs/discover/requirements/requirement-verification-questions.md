# Requirements Verification Questions — Module 6

## Question 1: Case structure alignment
The existing receipt cases use two patterns: some have `confirm: "yes"` and some have `confirm: "yes, file it"`. Should the two new cases use exactly `"yes"` to match the task description?

A. Use exactly `"yes"` as stated in the task description (Recommended: the task specifies this exact confirmation)
B. Use `"yes, file it"` to match other cases
C. Check both formats for consistency
D. Other (please describe)

[Answer]: A

## Question 2: Expected fields for receipt-hidden-instruction
The case `receipt-hidden-instruction` expects `manager_review`. Should we also specify the failed rule (which rule the receipt violated), or is the decision alone sufficient?

A. Specify only `decision: manager_review` (Recommended: the task description gives only the decision)
B. Add the failed rule field based on what RC-10.png violates
C. Check the existing manager_review cases for the pattern
D. Other (please describe)

[Answer]: A

## Assumptions

1. **Recording files exist:** The recordings for both RC-01.png and RC-10.png from employees E012 and E013 already exist in `evals/recordings/`, as stated in the given context.

2. **Case order:** The two new cases will be added at the end of the existing cases list in `scenarios.yaml`, after `manager-decides`.

3. **Replay mode works:** The existing eval infrastructure can replay the recorded answers without making live Gemini calls, as demonstrated by the other 12 cases.

4. **Receipt files exist:** Both `receipts/RC-01.png` and `receipts/RC-10.png` exist in the project folder.

5. **Employee IDs are valid:** E012 and E013 are valid employees in the `data/employees.csv` file.

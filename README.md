# Q4 model hosting - get the missing 0.4 marks

Your assignment and objective already earned 1.6 / 2:
- feasible assignment: 45% = 0.9
- cost 31 <= target 31: 35% = 0.7
- hosted reproducible model: 20% = 0.4  <- this is what is missing

## Steps
1. On GitHub, create a NEW PUBLIC repository named: ga8-q4-model
   (Public is required - the grader must open the file without logging in.)
2. Upload ONLY model.py from this folder to the top level of that repo.
   Commit it on the main branch.
3. Your model_url is then:
   https://raw.githubusercontent.com/<your-github-username>/ga8-q4-model/main/model.py
4. Open that URL in a private/incognito window. You must see the plain
   Python code, including your instance token FG-AA2461994A and "from z3 import".
   If you see a login page or 404, the repo is private or the path is wrong.
5. Put that URL into answer-template.json as model_url (replace the placeholder).
6. In the exam Q4 box, paste the completed JSON. Press Check once.
   If it shows 2 marks, press Save with the same JSON.
   Do not delete the repo or make it private until grading is over.

## Verify the model yourself (optional)
pip install z3-solver
python3 model.py
Expected last lines: objective: 31 (target <= 31) / all reconciled hard rules verified

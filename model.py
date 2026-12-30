"""
Formaliser's Gauntlet -- Meridian Logistics night-shift assignment.
Instance: FG-AA2461994A

Solver model written for Z3 (constraint programming / SMT optimisation).
Run with:  pip install z3-solver && python3 model.py

How the messy brief was formalised (the prose brief governs over the
machine-readable data snapshot, which is stale):

* Every job J1..J18 is assigned to exactly one packing line M1..M6.
* Section A (capacity): each line runs at most 4 jobs.
* Section B (clearances): a job may only run on a line it is cleared for.
* Section C (separations): listed job pairs must never share a line.
* Section D (tier precedence): the first job must be on a strictly
  higher-priority tier than the second. M1 is tier 1 ... M6 is tier 6,
  so "higher priority" means a strictly SMALLER line number.
* Section E is a distractor ("try to use at least four lines" is guidance
  only), so it is deliberately NOT encoded as a constraint.
* Section E2 (hard rule): line M1 runs EXACTLY 3 jobs (an equality).
* Sections F+G (governing exemption): J8 was provisionally barred from M6,
  but Section G waives that bar, so J8 is cleared for M1 and M6 as in
  Section B. The stale data block still says J8: [M1]; trusting it gives a
  feasible but suboptimal schedule that misses the cost target of 31.
* Objective: minimise the total running cost; target is at most 31.
"""

from z3 import And, Bool, If, Not, Optimize, Sum, sat

INSTANCE = "FG-AA2461994A"

JOBS = ['J1',
 'J2',
 'J3',
 'J4',
 'J5',
 'J6',
 'J7',
 'J8',
 'J9',
 'J10',
 'J11',
 'J12',
 'J13',
 'J14',
 'J15',
 'J16',
 'J17',
 'J18']
LINES = ['M1', 'M2', 'M3', 'M4', 'M5', 'M6']
TIER = {line: i + 1 for i, line in enumerate(LINES)}  # M1=tier 1 (highest priority)

# Running cost of each job on each line, transcribed from the brief.
COST = {'J1': {'M1': 8, 'M2': 13, 'M3': 1, 'M4': 13, 'M5': 11, 'M6': 11},
 'J2': {'M1': 3, 'M2': 12, 'M3': 8, 'M4': 7, 'M5': 12, 'M6': 9},
 'J3': {'M1': 12, 'M2': 3, 'M3': 7, 'M4': 13, 'M5': 13, 'M6': 13},
 'J4': {'M1': 8, 'M2': 11, 'M3': 13, 'M4': 8, 'M5': 2, 'M6': 10},
 'J5': {'M1': 12, 'M2': 7, 'M3': 10, 'M4': 7, 'M5': 10, 'M6': 1},
 'J6': {'M1': 9, 'M2': 12, 'M3': 8, 'M4': 8, 'M5': 8, 'M6': 1},
 'J7': {'M1': 7, 'M2': 11, 'M3': 1, 'M4': 11, 'M5': 9, 'M6': 8},
 'J8': {'M1': 8, 'M2': 7, 'M3': 8, 'M4': 11, 'M5': 8, 'M6': 1},
 'J9': {'M1': 9, 'M2': 1, 'M3': 10, 'M4': 10, 'M5': 9, 'M6': 13},
 'J10': {'M1': 9, 'M2': 10, 'M3': 11, 'M4': 2, 'M5': 10, 'M6': 11},
 'J11': {'M1': 7, 'M2': 1, 'M3': 8, 'M4': 13, 'M5': 10, 'M6': 13},
 'J12': {'M1': 1, 'M2': 11, 'M3': 13, 'M4': 9, 'M5': 8, 'M6': 10},
 'J13': {'M1': 7, 'M2': 11, 'M3': 11, 'M4': 3, 'M5': 7, 'M6': 12},
 'J14': {'M1': 13, 'M2': 10, 'M3': 11, 'M4': 8, 'M5': 9, 'M6': 1},
 'J15': {'M1': 8, 'M2': 9, 'M3': 1, 'M4': 13, 'M5': 11, 'M6': 10},
 'J16': {'M1': 2, 'M2': 10, 'M3': 10, 'M4': 10, 'M5': 10, 'M6': 1},
 'J17': {'M1': 12, 'M2': 7, 'M3': 8, 'M4': 3, 'M5': 8, 'M6': 12},
 'J18': {'M1': 7, 'M2': 10, 'M3': 12, 'M4': 7, 'M5': 3, 'M6': 7}}

# Section B clearances, reconciled with Sections F+G (see docstring: J8 -> M1, M6).
ELIGIBLE = {'J1': ['M1', 'M3', 'M6'],
 'J2': ['M1', 'M4', 'M5', 'M6'],
 'J3': ['M1', 'M2', 'M4', 'M6'],
 'J4': ['M1', 'M2', 'M5'],
 'J5': ['M2', 'M4', 'M6'],
 'J6': ['M2', 'M3', 'M5', 'M6'],
 'J7': ['M2', 'M3', 'M4', 'M6'],
 'J8': ['M1', 'M6'],
 'J9': ['M2', 'M5'],
 'J10': ['M4', 'M5'],
 'J11': ['M2', 'M3', 'M5'],
 'J12': ['M1', 'M3', 'M4', 'M5'],
 'J13': ['M3', 'M4', 'M6'],
 'J14': ['M1', 'M3', 'M6'],
 'J15': ['M3', 'M4', 'M5', 'M6'],
 'J16': ['M1', 'M5', 'M6'],
 'J17': ['M2', 'M3', 'M4'],
 'J18': ['M1', 'M5']}

# Section C: pairs that must never share a line.
SEPARATIONS = [('J1', 'J11'), ('J1', 'J12'), ('J14', 'J9'), ('J1', 'J18'), ('J11', 'J4')]

# Section D: (a, b) means tier(a) < tier(b), i.e. a is strictly higher priority.
PRECEDENCE = [('J11', 'J17'), ('J18', 'J14'), ('J11', 'J6'), ('J15', 'J14')]

CAPACITY = 4          # Section A: at most 4 jobs per line
EXACT_M1_COUNT = 3    # Section E2: M1 runs exactly 3 jobs
OBJECTIVE_TARGET = 31


def solve():
    # Decision variables: x[job, line] is True iff job is assigned to line.
    x = {(job, line): Bool(f"x_{job}_{line}") for job in JOBS for line in LINES}

    solver = Optimize()  # Z3 optimising solver

    # Every job goes to exactly one line, and only a line it is cleared for.
    for job in JOBS:
        solver.add(Sum([If(x[job, line], 1, 0) for line in ELIGIBLE[job]]) == 1)
        for line in LINES:
            if line not in ELIGIBLE[job]:
                solver.add(Not(x[job, line]))

    # Section A: capacity -- no line runs more than 4 jobs.
    for line in LINES:
        solver.add(Sum([If(x[job, line], 1, 0) for job in JOBS]) <= CAPACITY)

    # Section E2: M1 runs exactly 3 jobs (equality, not <= or >=).
    solver.add(Sum([If(x[job, "M1"], 1, 0) for job in JOBS]) == EXACT_M1_COUNT)

    # Section C: separated pairs never share a line.
    for a, b in SEPARATIONS:
        for line in LINES:
            solver.add(Not(And(x[a, line], x[b, line])))

    # Section D: tier precedence (strictly smaller tier number = higher priority).
    def tier_of(job):
        return Sum([TIER[line] * If(x[job, line], 1, 0) for line in LINES])

    for a, b in PRECEDENCE:
        solver.add(tier_of(a) < tier_of(b))

    # NOTE: Section E ("use at least four lines") is guidance only and is
    # intentionally not added as a constraint.

    # Objective: minimise total running cost.
    objective = Sum(
        [COST[job][line] * If(x[job, line], 1, 0) for job in JOBS for line in LINES]
    )
    solver.minimize(objective)

    assert solver.check() == sat, "no feasible assignment under the reconciled rules"
    model = solver.model()
    assignment = {
        job: next(line for line in LINES if model.eval(x[job, line]))
        for job in JOBS
    }
    total = sum(COST[job][assignment[job]] for job in JOBS)
    return assignment, total


def verify(assignment, total):
    """Independent plain-Python check of every reconciled hard rule."""
    assert set(assignment) == set(JOBS), "every job must be assigned exactly once"
    for job, line in assignment.items():
        assert line in ELIGIBLE[job], f"{job} is not cleared for {line}"
    for line in LINES:
        count = sum(1 for job in JOBS if assignment[job] == line)
        assert count <= CAPACITY, f"{line} runs {count} jobs, over capacity"
    assert sum(1 for job in JOBS if assignment[job] == "M1") == EXACT_M1_COUNT
    for a, b in SEPARATIONS:
        assert assignment[a] != assignment[b], f"{a} and {b} must not share a line"
    for a, b in PRECEDENCE:
        assert TIER[assignment[a]] < TIER[assignment[b]], (
            f"{a} must be on a higher-priority tier than {b}"
        )
    assert total == sum(COST[job][assignment[job]] for job in JOBS)
    assert total <= OBJECTIVE_TARGET, f"cost {total} misses target {OBJECTIVE_TARGET}"


if __name__ == "__main__":
    assignment, total = solve()
    verify(assignment, total)
    print("instance:", INSTANCE)
    for job in JOBS:
        print(f"{job} -> {assignment[job]}  (cost {COST[job][assignment[job]]})")
    for line in LINES:
        on_line = [job for job in JOBS if assignment[job] == line]
        print(line, "runs", len(on_line), "jobs:", ", ".join(on_line) or "-")
    print("objective:", total, "(target <= %d)" % OBJECTIVE_TARGET)
    print("all reconciled hard rules verified")

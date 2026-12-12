from evals.heldout import HELDOUT
from evals.run_evals import TASKS

ALL = TASKS + HELDOUT

def test_task_names_are_unique():
    names = [t["name"] for t in ALL]
    assert len(names) == len(set(names))

def test_every_task_is_well_formed():
    for t in ALL:
        assert t["task"] and callable(t["check"])
        assert all("/" not in f for f in t["setup"])

def test_heldout_set_has_five_tasks():
    assert len(HELDOUT) == 5
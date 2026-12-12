def out(sb, cmd):
    return sb.exec(cmd)[1].strip()

def run_script(sb, code):
    sb.exec("cat > _check.py << 'EOF'\n" + code + "EOF")
    return out(sb, "python _check.py")

ORDERS = ('[{"id": 1, "customer": "bob", "amount": 30}, '
          '{"id": 2, "customer": "alice", "amount": 20}, '
          '{"id": 3, "customer": "bob", "amount": 15}]\n')
WINDOW = "def moving_sum(values, k):\n    return [sum(values[i:i + k]) for i in range(len(values) - k)]\n"
WINDOW_TEST = ("from window import moving_sum\n"
               "assert moving_sum([1, 2, 3, 4], 2) == [3, 5, 7]\n"
               "assert moving_sum([5], 1) == [5]\n"
               "assert moving_sum([1, 2], 3) == []\n"
               "print('ok')\n")
STACK_CHECK = ("from stack import Stack\n"
               "s = Stack()\n"
               "assert s.is_empty() and s.size() == 0\n"
               "s.push(1)\n"
               "s.push(2)\n"
               "assert s.peek() == 2 and s.size() == 2\n"
               "assert s.pop() == 2 and s.pop() == 1\n"
               "for f in (s.pop, s.peek):\n"
               "    try:\n"
               "        f()\n"
               "    except IndexError:\n"
               "        pass\n"
               "    else:\n"
               "        raise SystemExit('no IndexError')\n"
               "print('ok')\n")

HELDOUT = [
    {"name": "json_summary",
     "task": "Write summary.py that reads orders.json and prints the total amount per customer, one line per customer in the format name: total, sorted by name. Run it.",
     "setup": {"orders.json": ORDERS},
     "check": lambda sb: out(sb, "python summary.py").splitlines() == ["alice: 20", "bob: 45"]},
    {"name": "off_by_one",
     "task": "test_window.py fails. Fix window.py so it passes. Do not change test_window.py.",
     "setup": {"window.py": WINDOW, "test_window.py": WINDOW_TEST},
     "check": lambda sb: out(sb, "python test_window.py") == "ok"
                         and out(sb, "cat test_window.py") == WINDOW_TEST.strip()},
    {"name": "stack_class",
     "task": "Create stack.py with a class Stack that has push(item), pop(), peek(), is_empty() and size(). pop and peek on an empty stack must raise IndexError. Also create test_stack.py with plain asserts, and run it.",
     "setup": {},
     "check": lambda sb: run_script(sb, STACK_CHECK) == "ok" and sb.exec("test -f test_stack.py")[0] == 0},
    {"name": "merge_csv",
     "task": "Write merge.py that reads a.csv and b.csv and writes merged.csv containing the header once, then all rows of a.csv, then all rows of b.csv. Run it.",
     "setup": {"a.csv": "name,score\nann,10\nbo,20\n", "b.csv": "name,score\ncy,30\n"},
     "check": lambda sb: out(sb, "cat merged.csv").splitlines() == ["name,score", "ann,10", "bo,20", "cy,30"]},
    {"name": "cli_args",
     "task": "Create greet.py, a command-line program with a required --name option and an optional --times option (default 1). It prints Hello, NAME! once per time. Run it with --name Ada --times 2.",
     "setup": {},
     "check": lambda sb: out(sb, "python greet.py --name Ada --times 2").splitlines() == ["Hello, Ada!", "Hello, Ada!"]
                         and out(sb, "python greet.py --name Bo") == "Hello, Bo!"
                         and sb.exec("python greet.py")[0] != 0},
]
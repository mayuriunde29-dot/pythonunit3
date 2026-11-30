"""Runs the application with scripted answers and echoes them, so a
realistic console transcript can be captured for the screenshots folder.
Usage: python tests/demo_runner.py "1|101|asha|..."  (answers separated by |)
"""
import builtins, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
answers = iter(sys.argv[1].split("|"))
def fake_input(prompt=""):
    try:
        a = next(answers)
    except StopIteration:
        raise EOFError
    print(f"{prompt}{a}")
    return a
builtins.input = fake_input
import main
main.main()

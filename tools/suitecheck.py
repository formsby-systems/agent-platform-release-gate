"""Known-failure test gate: fail only on NEW test failures, not on a tracked baseline.

    python3 -m tools.suitecheck                 # exit 0 when no failure is new; prints the new ones otherwise
    python3 -m tools.suitecheck --update        # rewrite the known list from this run (only after a deliberate review)
    python3 -m tools.suitecheck --root demo --known demo/known_failures.txt     # the included demo project

Large suites often carry failures that come from the environment, not the code (a missing library, an OS difference).
This gate lists those by name. A run passes when every failure is already on the list; any other failure is NEW and
blocks the release. Fewer failures than the list is fine and is reported. A run that crashed, was killed or ran zero tests
is never counted as a pass (see completed()).

failing_ids, completed and compare are unchanged from the original private platform tool. main() was adapted only to
take --root and --known and to use the current Python instead of a fixed virtualenv.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def failing_ids(output):
    ids = set()
    for line in output.splitlines():
        match = re.match(r'^(?:FAIL|ERROR): (.*?)(?: \(flags=.*)?$', line)
        if match:
            ids.add(match.group(1).strip())
    return ids


def completed(stderr, returncode, failing):
    """A run counts only if unittest reached its verdict: a 'Ran N tests' line with N > 0 and a final OK or FAILED, and
    a failing exit only when failures were listed. A crash, kill or import abort before that is never a pass."""
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    ran = next((re.match(r'Ran (\d+) tests?', line) for line in lines if line.startswith('Ran ')), None)
    final = lines[-1] if lines else ''
    if not ran or int(ran.group(1)) == 0 or not (final.startswith('OK') or final.startswith('FAILED')):
        return False
    return returncode == 0 or bool(failing)


def compare(current, known):
    return {'new': sorted(current - known), 'fixed': sorted(known - current)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--update', action='store_true')
    parser.add_argument('--root', default=str(ROOT), help='project directory containing a tests/ package')
    parser.add_argument('--known', default=None, help='known-failures file (default: <root>/tests/known_env_failures.txt)')
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    known_path = Path(args.known).resolve() if args.known else root / 'tests' / 'known_env_failures.txt'
    run = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'], cwd=root,
                         capture_output=True, text=True)
    current = failing_ids(run.stderr + run.stdout)
    summary = next((l for l in run.stderr.splitlines() if l.startswith('Ran ')), 'no result line')
    if not completed(run.stderr, run.returncode, current):
        print(f'SUITE_DID_NOT_COMPLETE: exit {run.returncode}, {summary}; the tests did not run to a verdict')
        print(run.stderr[-800:])
        return 2
    if args.update:
        known_path.write_text('\n'.join(sorted(current)) + '\n' if current else '', encoding='utf-8')
        print(f'{summary}; known list rewritten ({len(current)})')
        return 0
    known = {l.strip() for l in known_path.read_text(encoding='utf-8').splitlines() if l.strip()} if known_path.is_file() else set()
    diff = compare(current, known)
    print(f"{summary}; known {len(known)}, now {len(current)}, new {len(diff['new'])}, fixed {len(diff['fixed'])}")
    for name in diff['new']:
        print('NEW FAILURE:', name)
    return 1 if diff['new'] else 0


if __name__ == '__main__':
    raise SystemExit(main())

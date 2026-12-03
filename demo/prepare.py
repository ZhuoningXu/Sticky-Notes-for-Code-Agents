#!/usr/bin/env python3
"""Create a fresh coding-demo workspace without touching user notes or host config."""
import argparse
from pathlib import Path
import shlex
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, default=ROOT / 'development/.runs',
                        help='Existing configured repository or a subdirectory; creates a fresh subfolder')
    args = parser.parse_args()
    parent = args.parent.resolve(); parent.mkdir(parents=True, exist_ok=True)
    target = Path(tempfile.mkdtemp(prefix='coding-demo-', dir=parent))
    shutil.copytree(Path(__file__).parent / 'sample-project', target / 'repository',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    repo = target / 'repository'
    print('Fresh coding workspace: ' + str(repo))
    print('Open a new Codex or Claude Code chat with this working directory, then connect that exact chat in Sticky Notes.')
    print('Baseline: cd ' + shlex.quote(str(repo)) + ' && python3 -m unittest test_existing -v')
    print('After the task: python3 -m unittest test_existing acceptance -v')
    print('The acceptance tests intentionally fail before implementation. See demo/README.md or demo/CLAUDE_RECORDING.md.')


if __name__ == '__main__': main()

# Two ways to send the parser requirements

We ran the [same task](../../demo/sample-project/TASK.md) six times. In three runs the script put the requirements above the task. In the other three the Codex hook supplied them. All six solutions passed the seven tests.

| Run | Notes | Turn time | Solution |
| --- | --- | --- | --- |
| 1 | In message | 27.5 s | [manual-1.py](outputs/manual-1.py) |
| 2 | Automatic | 23.6 s | [auto-1.py](outputs/auto-1.py) |
| 3 | Automatic | 26.0 s | [auto-2.py](outputs/auto-2.py) |
| 4 | In message | 21.9 s | [manual-2.py](outputs/manual-2.py) |
| 5 | In message | 26.4 s | [manual-3.py](outputs/manual-3.py) |
| 6 | Automatic | 26.5 s | [auto-3.py](outputs/auto-3.py) |

Median turn times were 26.4 s with the notes in the message and 26.0 s with the hook. The ranges overlapped. Every solution changed only `duration.py`, kept the function signature, and imported only `re`.

Each run started in a fresh chat with a copy of the starter files. We used Codex `0.171.0-alpha.13.2` on macOS arm64 with `gpt-6-astra` at low reasoning effort. In the automatic runs, Codex received the same 397 bytes the hook saved for that turn. The other runs used Manual mode.

[Run the comparison](../../experiments/CODING_PILOT.md) · [Prompts and results](report.json) · [Notes entered in the macOS app](../native-coding/README.md)

"""A background job whose command ends in a status echo must not read as clean.

`cmd > log 2>&1; echo "exit=$?"` always exits 0, so the shell's own status says nothing
about the work. Five LulzBench publications reported "completed normally (exit code 0)"
on 2 December 2026 while every one of them had failed. The echoed number is the evidence.
"""
from tools.process_registry_notifications import unmask_status

PIPELINE = 'cd /repo && python3 scripts/publish.py --force > scratch/out.log 2>&1; echo "exit=$?"'


def test_the_echoed_status_replaces_the_shells_zero():
    code, note = unmask_status(PIPELINE, 0, "building...\nexit=1\n")
    assert code == 1
    assert note and "status echo" in note


def test_a_masked_command_with_no_marker_says_the_status_is_unknown():
    code, note = unmask_status(PIPELINE, 0, "building...\n")
    assert code == 0
    assert note and "cannot say whether the work succeeded" in note


def test_an_ordinary_command_is_untouched():
    assert unmask_status("python3 scripts/x.py", 0, "exit=1\n") == (0, None)
    assert unmask_status("python3 scripts/x.py", 3, "") == (3, None)

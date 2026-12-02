"""The scratch prune never walks a symlink out of the profile.

`~/.hermes/cache/scratch` was a symlink into a git checkout. The hourly pass walked it and
deleted that checkout's operator stop sentinels, lane state files, held lock files and three
publication candidates (2 December 2026). A scratch directory the profile owns is the only
thing this pass may delete from.
"""
import os
import pathlib

import hermes_constants_scratch as scratch


def _prune(root, tmp_path):
    return scratch.prune_idle_entries(root, 1, frozenset(), tmp_path / "prune.log")


def test_a_symlinked_root_is_refused_and_nothing_inside_it_is_deleted(tmp_path):
    real = tmp_path / "checkout" / "scratch"
    real.mkdir(parents=True)
    (tmp_path / "checkout" / ".git").mkdir()      # a repository, not a scratch directory
    victim = real / "lulzbench-autolane.stop"
    victim.write_text("operator STOP\n")
    os.utime(victim, (0, 0))

    link = tmp_path / "cache" / "scratch"
    link.parent.mkdir()
    link.symlink_to(real)

    assert _prune(link, tmp_path) == 0
    assert victim.exists(), "a prune through a symlink deleted a file it does not own"
    log = (tmp_path / "prune.log").read_text()
    assert "resolves inside the git work tree" in log and str(tmp_path / "checkout") in log


def test_a_real_directory_is_still_pruned(tmp_path):
    scratch_dir = tmp_path / "cache" / "scratch"
    scratch_dir.mkdir(parents=True)
    old = scratch_dir / "old-entry"
    old.mkdir()
    (old / "file").write_text("x")
    os.utime(old / "file", (0, 0))
    os.utime(old, (0, 0))
    assert _prune(scratch_dir, tmp_path) == 1
    assert not old.exists()

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import organizer as o


def make(tmp_path, names):
    for n in names:
        (tmp_path / n).write_text("x")


def test_category_for():
    assert o.category_for(Path("a.PNG")) == "Images"
    assert o.category_for(Path("a.pdf")) == "Documents"
    assert o.category_for(Path("a.unknown")) == "Other"


def test_organize_moves_files(tmp_path):
    make(tmp_path, ["a.jpg", "b.pdf", "c.xyz"])
    o.organize(tmp_path)
    assert (tmp_path / "Images" / "a.jpg").exists()
    assert (tmp_path / "Documents" / "b.pdf").exists()
    assert (tmp_path / "Other" / "c.xyz").exists()


def test_dry_run_moves_nothing(tmp_path):
    make(tmp_path, ["a.jpg"])
    moves = o.organize(tmp_path, dry_run=True)
    assert len(moves) == 1
    assert (tmp_path / "a.jpg").exists()
    assert not (tmp_path / "Images").exists()


def test_collision_gets_new_name(tmp_path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Images" / "a.jpg").write_text("old")
    make(tmp_path, ["a.jpg"])
    o.organize(tmp_path)
    assert (tmp_path / "Images" / "a (1).jpg").exists()
    assert (tmp_path / "Images" / "a.jpg").read_text() == "old"


def test_undo_restores(tmp_path):
    make(tmp_path, ["a.jpg", "b.pdf"])
    o.organize(tmp_path)
    assert o.undo(tmp_path) == 2
    assert (tmp_path / "a.jpg").exists() and (tmp_path / "b.pdf").exists()
    assert not (tmp_path / "Images").exists()


def test_hidden_files_ignored(tmp_path):
    make(tmp_path, [".hidden.jpg"])
    assert o.organize(tmp_path) == []

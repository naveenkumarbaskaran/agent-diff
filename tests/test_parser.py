from agent_diff.parser import parse_diff, Hunk

SAMPLE_DIFF = """\
--- a/src/foo.py
+++ b/src/foo.py
@@ -1,3 +1,5 @@
 def foo():
+    # this function returns a value
+    return 42
-    return 0
 pass
"""

def test_parse_returns_hunks():
    hunks = parse_diff(SAMPLE_DIFF)
    assert len(hunks) == 1

def test_hunk_has_correct_file():
    hunks = parse_diff(SAMPLE_DIFF)
    assert hunks[0].file == "src/foo.py"

def test_added_lines_captured():
    hunks = parse_diff(SAMPLE_DIFF)
    added = hunks[0].all_added
    assert "return 42" in added

def test_removed_lines_captured():
    hunks = parse_diff(SAMPLE_DIFF)
    assert any("return 0" in l for l in hunks[0].removed_lines)

def test_empty_diff_returns_empty():
    assert parse_diff("") == []

def test_multi_file_diff():
    diff = """\
--- a/a.py
+++ b/a.py
@@ -1 +1 @@
-old
+new
--- a/b.py
+++ b/b.py
@@ -1 +1 @@
-x
+y
"""
    hunks = parse_diff(diff)
    assert len(hunks) == 2
    assert {h.file for h in hunks} == {"a.py", "b.py"}

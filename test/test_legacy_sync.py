"""Entries, events and dreams from before 2.0 have no change time. The phone carries them
to a second PC with "updated": "", and that PC must keep them (it threw them away)."""
import importlib.machinery, importlib.util, json, os, sys, tempfile

data = tempfile.mkdtemp()
os.environ.update(MOODLOG_DATA_DIR=data, MOODLOG_CONFIG_DIR=tempfile.mkdtemp(), MOODLOG_LANG="en")
here = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader("moodlog", os.path.join(here, "..", "src", "moodlog"))
spec = importlib.util.spec_from_loader("moodlog", loader)
m = importlib.util.module_from_spec(spec)
loader.exec_module(m)

# the first PC: a moods.csv written before 2.0 (no id, no updated)
with open(os.path.join(data, "moods.csv"), "w", encoding="utf-8") as f:
    f.write("date,time,mood,note\n2026-10-30,09:00,3,old entry\n")
state = m.sync_with_phone(json.dumps({"entries": [], "events": [], "deleted": []}))
old = [e for e in state["entries"] if e["note"] == "old entry"]
assert old and old[0]["updated"] == m.OLDEST_STAMP and old[0]["id"], old

# a second PC gets them from the phone, which kept "updated": ""
second = tempfile.mkdtemp()
os.environ["MOODLOG_DATA_DIR"] = second
phone = {"entries": [dict(old[0], updated="")],
         "events": [{"id": "ev1", "date": "2026-10-31", "kind": "other", "title": "old event", "note": "", "updated": ""}],
         "dreams": [{"id": "dr1", "date": "2026-10-31", "feeling": "", "tags": [], "text": "old dream", "updated": ""}],
         "deleted": []}
state = m.sync_with_phone(json.dumps(phone))
assert any(e["note"] == "old entry" for e in state["entries"]), state["entries"]
assert any(e["title"] == "old event" for e in state["events"]), state["events"]
assert any(d["text"] == "old dream" for d in state["dreams"]), state["dreams"]
# and a real change made later still wins
newer = dict(old[0], note="changed on the phone", updated="2026-11-29T04:00:00.000Z")
state = m.sync_with_phone(json.dumps({"entries": [newer], "events": [], "deleted": []}))
assert [e["note"] for e in state["entries"]] == ["changed on the phone"], state["entries"]
print("LEGACY SYNC OK")

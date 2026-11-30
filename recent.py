"""Print a compact list of recent posts (topics, hooks and prompts) so the team can avoid repeats without reading the whole log.
Usage: python3 recent.py [days=60]"""
import json, sys, datetime as dt
days = int(sys.argv[1]) if len(sys.argv) > 1 else 60
cut = (dt.date.today() - dt.timedelta(days=days)).isoformat()
for e in json.load(open("content/log.json")):
    if e["date"] >= cut:
        print(f'{e["date"]} | {e.get("type")} | {e.get("topic")} | hook: {e.get("cover_hook")}')
        for it in e.get("items", []) + e.get("light_texts", []):
            print("   -", it.replace("\n", " ")[:140])

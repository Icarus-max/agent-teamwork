"""Bound the worker reply and only carry it across explicit same-job retries."""
import json
import pathlib
import re
import sys

action, folder, key, model, job = sys.argv[1:6]
if not re.fullmatch(r'[a-zA-Z0-9_-]+', key):
    sys.exit('Invalid task ID')
path = pathlib.Path(folder) / (key + '.brief')
if action == 'read':
    if not path.is_file() or path.is_symlink():
        sys.exit('No saved brief for this ID')
    entry = json.loads(path.read_text(encoding='utf-8'))
    if (entry['model'], entry['job']) != (model, job):
        sys.exit('Model or job directory changed')
    print(entry['summary'])
else:
    reply = pathlib.Path(sys.argv[6]).read_text(encoding='utf-8').strip()
    if not reply:
        sys.exit('Empty reply')
    if len(reply) > 700:
        reply = reply[:450] + '\n[已截断，需核对结果]\n' + reply[-200:]
    with path.open('x', encoding='utf-8') as out:
        json.dump(dict(model=model, job=job, summary=reply), out, ensure_ascii=False)
    print(reply)

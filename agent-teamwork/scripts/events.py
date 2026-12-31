"""Show only worker actions, never store the raw event stream."""
import datetime
import json
import re
import sys

def clean(value):
    text = re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f]', '', str(value))
    text = re.sub(r'(?i)(bearer\s+|(?:api[_-]?key|password|token|secret)["\x27]?\s*[:=]\s*["\x27]?)[^\s"\x27,;]+', r'\1***', text)
    return re.sub(r'\bsk-[\w-]{12,}', '***', text)

def show(message):
    print(datetime.datetime.now().strftime('[%H:%M:%S]'), clean(message), flush=True)

totals = {}
started = set()
for line in sys.stdin:
    try:
        event = json.loads(line)
    except ValueError:
        continue
    kind = event.get('type')
    item = event.get('item') or {}
    action = item.get('type')
    if kind == 'turn.completed' and len(sys.argv) > 1:
        usage = event.get('usage') or {}
        for field in ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens'):
            value = usage.get(field)
            if type(value) is int and value >= 0:
                totals[field] = totals.get(field, 0) + value
        if totals:
            with open(sys.argv[1], 'w', encoding='utf-8') as report:
                print('Token ', ' '.join(f'{k}={v}' for k, v in totals.items()), file=report)
    elif kind in ('turn.failed', 'error'):
        show('错误 ' + str(event.get('message') or (event.get('error') or {}).get('message', '')))
    elif kind in ('item.started', 'item.completed'):
        done = kind == 'item.completed'
        if action == 'command_execution':
            key = item.get('id')
            if not done or key not in started:
                show('$ ' + item.get('command', ''))
                started.add(key)
            if done:
                output = item.get('aggregated_output')
                if output:
                    print(clean(output).rstrip(), flush=True)
                show(f"退出码 {item.get('exit_code')}  {item.get('status', '')}")
        elif done and action == 'file_change':
            for change in item.get('changes', []):
                show(f"{item.get('status')}  {change.get('kind')}  {change.get('path')}")
        elif done and action == 'agent_message' and item.get('phase') == 'commentary':
            show(item.get('text', ''))

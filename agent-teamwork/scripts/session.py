"""Store a model preference per Codex thread. No prompts or transcripts."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['status', 'on', 'off', 'switch', 'route', 'level'])
parser.add_argument('model', nargs='?')
options = parser.add_mutually_exclusive_group()
options.add_argument('--mode', choices=['normal', 'auto'], help=argparse.SUPPRESS)
options.add_argument('--participation', choices=['high', 'low'])
args = parser.parse_args()
if args.participation:
    args.mode = 'normal' if args.participation == 'high' else 'auto'
thread = os.environ.get('CODEX_THREAD_ID', '')
if not re.fullmatch(r'[a-zA-Z0-9_-]{1,128}', thread):
    parser.error('未获取当前对话 ID，不使用全局默认值')
base = Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')
path = base / 'agent-teamwork-state' / (thread + '.json')
state = {'enabled': False, 'model': None, 'mode': 'normal'}
if path.exists() and args.action != 'off':
    state.update(json.loads(path.read_text(encoding='utf-8')))
if args.action in ('status', 'off', 'route') and (args.model or args.mode):
    parser.error('此操作不接受模型或模式参数')
if args.action == 'off':
    if path.exists():
        path.unlink()
elif args.action in ('on', 'switch', 'route'):
    if args.action == 'route' and not state['enabled']:
        parser.error('当前对话未开启协作')
    if args.action == 'switch' and not args.model:
        parser.error('请指定执行模型')
    model = args.model or state['model']
    if not model:
        parser.error('请先选择执行模型')
    try:
        models = json.loads((base/'cc-switch-model-catalog.json').read_text(encoding='utf-8-sig'))['models']
    except (OSError, ValueError, KeyError):
        parser.error('模型目录不可用，保持原设置')
    if not any(m.get('slug') == model and m.get('visibility') == 'list'
               and m.get('supported_in_api') is True for m in models):
        parser.error('模型未列出，保持原设置')
    if args.action == 'route':
        print(state['mode'], model, sep='\t')
        raise SystemExit
    state.update(model=model, enabled=args.action == 'on' or state['enabled'],
                 mode=args.mode or state['mode'])
elif args.action == 'level':
    if args.model or not args.mode:
        parser.error('请使用 level --participation high 或 low')
    state['mode'] = args.mode
if args.action in ('on', 'switch', 'level'):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w') as f:
        json.dump(state, f)
    os.replace(f.name, path)
print(' · '.join(filter(None, [
    '协作已开启' if state['enabled'] else '协作已关闭',
    state['model'],
    '主模型参与度低' if state['mode'] == 'auto' else '主模型参与度高',
])))

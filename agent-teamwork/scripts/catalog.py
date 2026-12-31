import json,sys
models=json.load(open(sys.argv[1],encoding='utf-8-sig'))['models']
for m in models:
    if m.get('visibility')!='list' or m.get('supported_in_api') is not True: continue
    if sys.argv[2]=='--list':
        print(m['slug'],m.get('display_name',''),(m.get('description') or '')[:120].replace('\n',' '),sep='\t')
    elif m['slug']==sys.argv[2]:
        print(m.get('default_reasoning_level') or 'medium')
        break
else:
    if sys.argv[2]!='--list': sys.exit(2)

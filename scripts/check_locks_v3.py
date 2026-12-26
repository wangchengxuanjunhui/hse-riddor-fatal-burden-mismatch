# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'C:\Users\ThinkBook\Desktop\MyAIWork\_ops\submission-locks.json', encoding='utf-8'))
locks = d['locks']
from collections import Counter
print('total', len(locks), 'states', dict(Counter(v.get('state') for v in locks.values())))
print('updated', d['updated'])
for k, v in locks.items():
    s = json.dumps(v, ensure_ascii=False)
    if '安全与环境工程' in s or 'RIDDOR' in s or 'riddor' in s.lower() or 'HSE' in s:
        print('HIT', k, v.get('state'), v.get('targets'))
print('has_aqhj_env:', any('安全与环境工程' in json.dumps(v, ensure_ascii=False) and v.get('state') == 'locked' for v in locks.values()))

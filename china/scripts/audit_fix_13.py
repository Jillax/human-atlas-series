"""Strict acceptance for the 13 corrections; missing work never passes."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / 'scripts/parts'
TARGETS = ['culture-tourism','food-beverages','furniture-home','tcm-herbs',
           'rare-earth-minerals','high-speed-rail','uav-low-altitude','film-gaming',
           'compute-east-west','smallgoods-toys','expo-dutyfree','commercial-space','laser-additive']


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def main():
    fields = {x['slug']:x for x in read(ROOT/'web/data/full_60_data.json')['fields']}
    before = read(PARTS/'codex_fix_13_before.json')
    patch = read(PARTS/'codex_fix_13.json')
    errors=[]
    for slug,old in before['locked_47'].items():
        if fields.get(slug)!=old:
            errors.append(f'LOCKED_ENTRY_CHANGED: {slug}')
    for slug in TARGETS:
        if slug not in patch:
            errors.append(f'MISSING_CORRECTION: {slug}')
            continue
        q=patch[slug]
        if len([v for v in q.get('provinces',{}).values() if isinstance(v,(int,float)) and v>0])<12:
            errors.append(f'LESS_THAN_12_OBSERVED_PROVINCES: {slug}')
        if not q.get('source_ref'):
            errors.append(f'MISSING_SOURCE: {slug}')
        if len(q.get('metric_label',''))>28:
            errors.append(f'METRIC_LABEL_TOO_LONG: {slug}')
    result={'locked_entries':47,'locked_unchanged':not any(e.startswith('LOCKED_') for e in errors),
            'corrections_present':len(patch),'corrections_required':13,
            'accepted':not errors,'errors':errors,
            'note':'Positive observed regions only; zero placeholders and source mentions are not coverage.'}
    (PARTS/'codex_fix_13_acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if not errors else 1


if __name__=='__main__':
    raise SystemExit(main())

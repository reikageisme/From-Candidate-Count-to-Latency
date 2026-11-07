"""Synthetic fixtures, no inference/timing benchmark."""
import importlib.util
import json
from collections import Counter
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location('laptop_'+name, SIM/'studies/laptop_seg'/f'{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_order_balances_stage_position_and_labels():
    run = load('run')
    counts = Counter()
    for image in (0,1):
        for rep in range(8):
            order = run.aa_order(rep,image)
            assert sorted(order) == [('forward','A'),('forward','B'),('total','A'),('total','B')]
            for pos, (s,l) in enumerate(order):
                counts[image,s,l,pos] += 1
    assert set(counts.values()) == {2}


def fixture(path):
    (path/'manifest.json').write_text(json.dumps({'config':{'n_images':2,'repeats':8}}))
    rows = [dict(kind='pin_start',verify={'passed':True})]
    rows += [dict(kind='reference',flagged=False,ratio=1.0) for _ in range(4)]
    rows += [dict(kind='timing',image=i,stage=s,label=l,ns=1000000,rep=r)
             for i in ('a','b') for s in ('forward','total') for l in ('A','B') for r in range(8)]
    rows += [dict(kind='pin_end',verify={'passed':True}),dict(kind='done')]
    return rows


def save(path, rows):
    (path/'raw.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))


def test_complete_aa_is_smoke_only(tmp_path):
    rows = fixture(tmp_path)
    save(tmp_path,rows)
    r = load('analyze').analyze(tmp_path)
    assert r['feasibility_pass'] and not r['inference_allowed']
    assert r['stages']['total']['aa_mde_fraction'] == 0


@pytest.mark.parametrize('fault', ['repeat','duplicate_rep','flag','pin','incomplete'])
def test_faults_cannot_be_promoted(tmp_path,fault):
    rows = fixture(tmp_path)
    if fault == 'repeat':
        del rows[5]
    if fault == 'duplicate_rep':
        rows[5]['rep'] = 1
    if fault == 'flag':
        rows[1]['flagged'] = True
    if fault == 'pin':
        rows[0]['verify']['passed'] = False
    if fault == 'incomplete':
        rows.pop()
    save(tmp_path,rows)
    assert not load('analyze').analyze(tmp_path)['feasibility_pass']

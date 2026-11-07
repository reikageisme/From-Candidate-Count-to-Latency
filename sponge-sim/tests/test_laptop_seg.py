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


@pytest.mark.parametrize('repeats',[8,16])
def test_order_balances_stage_position_and_labels(repeats):
    run = load('run')
    counts = Counter()
    for image in (0,1):
        for rep in range(repeats):
            order = run.aa_order(rep,image)
            assert sorted(order) == [('forward','A'),('forward','B'),('total','A'),('total','B')]
            for pos, (s,l) in enumerate(order):
                counts[image,s,l,pos] += 1
    assert set(counts.values()) == {repeats//4}


def fixture(path, n=2):
    (path/'manifest.json').write_text(json.dumps({'config':{'n_images':n,'repeats':8}}))
    rows = [dict(kind='pin_start',verify={'passed':True})]
    rows += [dict(kind='reference',flagged=False,ratio=1.0) for _ in range(n+2)]
    rows += [dict(kind='timing',image=i,stage=s,label=l,ns=1000000,rep=r)
             for i in (str(k) for k in range(n)) for s in ('forward','total') for l in ('A','B') for r in range(8)]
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


@pytest.mark.parametrize('noisy', [False,True])
def test_full_controls_require_mde_gate_too(tmp_path,noisy):
    rows = fixture(tmp_path,20)
    m = json.loads((tmp_path/'manifest.json').read_text())
    m['config'].update(smoke=False,max_reference_flags=2,max_mde_fraction=.01)
    (tmp_path/'manifest.json').write_text(json.dumps(m))
    if noisy:
        for row in rows:
            if row['kind']=='timing' and row['stage']=='total' and row['label']=='A':
                row['ns'] *= 1.1 if int(row['image'])%2 else .9
    save(tmp_path,rows)
    r = load('analyze').analyze(tmp_path)
    assert r['feasibility_pass'] and r['quality_pass'] is (not noisy)
    assert not r['inference_allowed']


def test_high_qos_requires_control_and_disabled_throttling():
    qos=load('windows_qos')
    assert qos.high_readback_ok(dict(control_mask=1,state_mask=0))
    assert not qos.high_readback_ok(dict(control_mask=0,state_mask=0))
    assert not qos.high_readback_ok(dict(control_mask=1,state_mask=1))


def test_cpu_diagnostic_retains_high_fractions_and_detects_wait_like_spike():
    m=load('analyze_cpu')
    rows=[dict(kind='timing',image='i',stage='forward',label='A',rep=i,ns=wall,process_cpu_ns=cpu)
          for i,(wall,cpu) in enumerate([(100,110),(100,100),(100,100),(1000,100)])]
    result=m.summarize(rows)['stages']['forward']
    assert result['n_highwall']==1 and result['highwall_low_cpu_share']==1
    assert result['highwall_trials'][0]['cpu_over_wall']==.1
    assert result['median_cpu_over_wall']==1  # >1 trial retained
    rows[0]['process_cpu_ns']=None
    with pytest.raises(ValueError):
        m.summarize(rows)


def test_pdh_missing_is_not_zero_and_over100_is_retained():
    m=load('pdh_cpu')
    assert m.valid_value(0,0,250.0)==250.0
    assert m.valid_value(0,1,0.0)==0.0
    assert m.valid_value(0,5,0.0) is None
    assert m.valid_value(5,0,0.0) is None


def test_pdh_descriptive_correlations_preserve_undefined_and_missing():
    import sys
    sys.path.insert(0,str(SIM/'studies/laptop_seg'))
    m=load('analyze_pdh')
    assert m.correlation([(1,2),(2,2)])['spearman'] is None
    assert m.correlation([(1,None),(2,3)])['n']==1
    assert m.correlation([(1,3),(2,2),(3,1)])['spearman']==-1
    assert m.describe([None,0,200])==dict(valid=2,minimum=0,median=100,maximum=200)

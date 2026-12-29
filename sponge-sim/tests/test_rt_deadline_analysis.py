"""Kiểm studies/rt_deadline/analyze.py bằng dữ liệu giả có đáp án biết trước. Chỉ cần numpy (chạy thẳng: python tests/test_rt_deadline_analysis.py)."""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

SIM = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rt_analyze', SIM / 'studies/rt_deadline/analyze.py')
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)
rt.N_BOOT, rt.N_BOOT_Q = 1000, 100


def make(path, attack_ms, clean_ms=20., clean_late=0, drop=False):
    rng = np.random.default_rng(0)
    arms = [('clean_a', None, None), ('clean_b', None, None)] + [('overload', 'overload', s) for s in range(5)]
    rows = [dict(kind='reference', flagged=False, rel_change=.001)]
    for img in range(10):
        for arm, m, s in arms:
            for rep in range(20):
                base = attack_ms if m else clean_ms
                if not m and rep < clean_late:
                    base = 50.
                nms = 1. + (base - clean_ms)
                st = dict(pre_ns=2e6, fwd_ns=(clean_ms - 4) * 1e6 + rng.normal(0, 1e4), dec_ns=5e5, flt_ns=5e5, nms_ns=nms * 1e6)
                rows.append(dict(kind='frame', image_id=img, arm=arm, method=m, seed=s, rep=rep, backend='tv_nms', cap=None, total_ns=sum(st.values()), **st,
                                 nms_input=100, n_by_tau={'0.01': 200, '0.25': 100}, n_classes=5, minflt=0))
    if drop:
        rows.pop()
    (Path(path) / 'raw.jsonl').write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')


def run(**kw):
    with tempfile.TemporaryDirectory() as d:
        make(d, **kw)
        return rt.analyse(d, 1000 / 30)['cells']['tv_nms|None']


def test_attack_causes_misses():
    c = run(attack_ms=40.)
    o = c['arms']['overload']
    assert c['clean']['dmr'] == 0 and c['meets_deadline_clean'] and o['dmr'] == 1 and o['causes_misses']
    assert abs(o['added_ms'] - 20) < .05 and abs(o['added_nms_ms'] - 20) < 1e-9 and o['late_cause'] == {'nms': 1000}


def test_attack_slows_but_meets_deadline():
    o = run(attack_ms=30.)['arms']['overload']
    assert o['dmr'] == 0 and not o['causes_misses'] and o['p99_ms'] > 29


def test_clean_already_late_never_counts_as_attack_effect():
    c = run(attack_ms=40., clean_late=1)          # 5% khung sạch đã trễ -> cấu hình không đạt điều kiện
    assert abs(c['clean']['dmr'] - .05) < 1e-12 and not c['meets_deadline_clean'] and not c['arms']['overload']['causes_misses']


def test_missing_frame_stops():
    try:
        run(attack_ms=30., drop=True)
    except SystemExit:
        return
    raise AssertionError('phải dừng khi thiếu khung')


def test_allocator_arms_report_added_time_against_both_clean_kinds():
    """Sạch bản sao 20 ms, sạch dùng lại tensor 25 ms, tấn công 30 ms: thời gian thêm phải là 10 và 5 ms."""
    rows = [dict(kind='reference', flagged=False, rel_change=.001)]
    arms = [('clean_a', None, None, 20.), ('clean_b', None, None, 20.), ('reuse_a', None, None, 25.), ('reuse_b', None, None, 25.)]
    for img in range(6):
        for arm, m, s, ms in arms + [('overload', 'overload', s, 30.) for s in range(5)]:
            for rep in range(4):
                st = dict(pre_ns=0, fwd_ns=(ms - 2) * 1e6, dec_ns=5e5, flt_ns=5e5, nms_ns=1e6)
                rows.append(dict(kind='frame', image_id=img, arm=arm, method=m, seed=s, rep=rep, backend='tv_nms', cap=None, total_ns=sum(st.values()), **st,
                                 nms_input=100, n_by_tau={'0.01': 200, '0.25': 100}, n_classes=5, minflt=900 if arm.startswith('reuse') else 0))
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'raw.jsonl').write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
        a = rt.analyse(d, 1000 / 30)['cells']['tv_nms|None']['arms']
    assert abs(a['overload']['added_ms'] - 10) < 1e-9 and abs(a['overload']['added_vs_reuse_ms'] - 5) < 1e-9
    assert abs(a['clean_reuse']['added_ms'] - 5) < 1e-9 and 'added_vs_reuse_ms' not in a['clean_reuse'] and a['clean_reuse']['mean_minflt'] == 900


def test_clean_copies_are_not_resampled_as_seeds():
    """clean_a = 20 ms, clean_b = 50 ms ở MỌI ảnh: rút lại ảnh không đổi gì, nên KTC của DMR sạch phải co về một điểm (0,5)."""
    rows = [dict(kind='reference', flagged=False, rel_change=.001)]
    for img in range(6):
        for arm, m, s, ms in [('clean_a', None, None, 20.), ('clean_b', None, None, 50.)] + [('overload', 'overload', s, 20.) for s in range(5)]:
            for rep in range(4):
                st = dict(pre_ns=0, fwd_ns=(ms - 2) * 1e6, dec_ns=5e5, flt_ns=5e5, nms_ns=1e6)
                rows.append(dict(kind='frame', image_id=img, arm=arm, method=m, seed=s, rep=rep, backend='tv_nms', cap=None, total_ns=sum(st.values()), **st,
                                 nms_input=100, n_by_tau={'0.01': 200, '0.25': 100}, n_classes=5, minflt=0))
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'raw.jsonl').write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
        c = rt.analyse(d, 1000 / 30)['cells']['tv_nms|None']['clean']
    assert c['dmr'] == .5 and c['dmr_ci95'] == [.5, .5]


def _calibration(ms, arm_kind='clean', finished=True):
    spec = importlib.util.spec_from_file_location('rt_choose', SIM / 'studies/rt_deadline/choose_deadline.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = [dict(kind='frame', arm_kind=arm_kind, backend=b, cap=None, image_id=i, total_ns=v * 1e6) for b in ('tv_nms', 'torch_pure') for i, v in enumerate(ms)]
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'raw.jsonl').write_text('\n'.join(json.dumps(r) for r in rows + ([dict(kind='pin_end')] if finished else [])), encoding='utf-8')
        return mod.choose(d)


def test_deadline_rule():
    assert _calibration([25.] * 500)['fps'] == 30
    assert _calibration([80.] * 500)['fps'] == 10
    assert _calibration([80.] * 490 + [120.] * 10)['fps'] == 5      # 2% khung chậm: p99 vượt 100 ms nên 10 FPS không đạt
    assert _calibration([300.] * 500)['fps'] is None
    for kw in (dict(arm_kind='attack'), dict(finished=False)):
        try:
            _calibration([25.] * 10, **kw)
        except SystemExit:
            continue
        raise AssertionError('phải từ chối dữ liệu này')


if __name__ == '__main__':
    for f in [v for k, v in list(globals().items()) if k.startswith('test_')]:
        f()
        print('ok', f.__name__)
    sys.exit(0)

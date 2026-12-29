"""Kiểm studies/rt_confirm/analyze_confirm.py bằng dữ liệu giả có đáp án biết trước (chỉ numpy). Chạy: python tests/test_rt_confirm_analysis.py"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

SIM = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('confirm', SIM / 'studies/rt_confirm/analyze_confirm.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
c.rt.N_BOOT, c.rt.N_BOOT_Q = 1000, 50
CONDS = [(b, cap) for b in ('torch_pure', 'tv_nms') for cap in (None, 300)]


def stream_rows(env, rng):
    rows = [dict(kind='reference', flagged=False, rel_change=.001)]
    for img in range(20):
        for arm, kind, m, nms in (('clean_a', 'clean', None, .2), ('clean_b', 'clean', None, .2), ('overload_img', 'attack', 'overload_img', 20.), ('inject_max', 'inject', None, 6.)):
            for be, cap in CONDS:
                for rep in range(5):
                    x = nms if be == 'torch_pure' or arm == 'inject_max' else .5
                    if arm == 'overload_img' and be == 'torch_pure' and img >= 5:
                        x = 5.                         # chỉ 5/20 ảnh trễ hạn
                    fwd = 18 + rng.normal(0, .01) + (30 if env == 'thuong' and arm == 'inject_max' and be == 'tv_nms' and rep == 0 else 0)      # 1/5 khung khựng ở môi trường THƯỜNG
                    st = dict(pre_ns=2e6, fwd_ns=fwd * 1e6, dec_ns=2e5, flt_ns=1e5, nms_ns=x * 1e6)
                    rows.append(dict(kind='frame', image_id=img, arm=arm, arm_kind=kind, method=m, seed=None, rep=rep, backend=be, cap=cap, total_ns=sum(st.values()), **st,
                                     nms_input=100, n_by_tau={'0.01': 200, '0.25': 100}, n_classes=5, minflt=0))
    return rows


def build(root, drop=False):
    rng = np.random.default_rng(0)
    for lv, envs in ((5, ('yen', 'thuong', 'thuong', 'yen')), (4, ('thuong', 'yen', 'yen', 'thuong'))):
        for k, env in enumerate(envs, 1):
            d = root / f'cores{lv}/{k}_{env}'
            (d / 'run').mkdir(parents=True)
            rows = stream_rows(env, rng)
            if drop and lv == 4 and k == 2:
                rows.pop()
            (d / 'run/raw.jsonl').write_text('\n'.join(map(json.dumps, rows)) + '\n', encoding='utf-8')
            (d / 'DONE').touch()
    (root / 'alloc').mkdir()
    for i in range(1, 7):
        g = 'F' if i % 3 == 0 else 'D'
        shift = 0. if g == 'F' else (5. if i % 2 else -5.)                                                                                          # chiều đổi giữa các tiến trình
        rows = [dict(kind='pin')]
        for img in range(4):
            for arm, kind, s, t in (('clean_a', 'clean', None, 300.), ('clean_b', 'clean', None, 300.), ('reuse_a', 'clean_reuse', None, 300 + shift), ('reuse_b', 'clean_reuse', None, 300 + shift),
                                    ('overload', 'attack', 0, 309.), ('overload', 'attack', 1, 311.)):
                rows += [dict(kind='frame', image_id=img, arm=arm, arm_kind=kind, seed=s, total_ns=(t + rng.normal(0, .01)) * 1e6, minflt=100) for _ in range(4)]
        (root / f'alloc/p{i:02d}_{g}.jsonl').write_text('\n'.join(map(json.dumps, rows + [dict(kind='done')])) + '\n', encoding='utf-8')


def run(t, **kw):
    root = Path(t) / 'run'
    build(root, **kw)
    sys.argv = ['x', str(root), str(Path(t) / 'out')]
    c.main()
    return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in (Path(t) / 'out').glob('*.json')}


def test_known_answers():
    with tempfile.TemporaryDirectory() as t:
        r = run(t)
        a = r['cores5_yen']['cells']['torch_pure|None']['arms']['overload_img']
        assert a['n_frames'] == 200 and abs(a['dmr'] - .25) < 1e-12 and a['causes_misses']                      # hai lượt gộp thành 10 lần lặp
        i = r['cores5_yen']['cells']['tv_nms|None']['arms']['inject_max']
        assert i['dmr'] == 0 and not i['causes_misses'] and r['cores5_yen']['stalls']['tv_nms|None|inject_max']['stalls'] == 0
        o = r['cores4_thuong']['cells']['tv_nms|None']['arms']['inject_max']
        assert abs(o['dmr'] - .2) < 1e-12 and r['cores4_thuong']['stalls']['tv_nms|None|inject_max'] == dict(n=200, stalls=40, p999_ms=r['cores4_thuong']['stalls']['tv_nms|None|inject_max']['p999_ms'])
        d = r['summary']['env_difference']['cores4|tv_nms|None|inject_max']
        assert abs(d['diff'] - .2) < 1e-12 and r['summary']['env_difference']['cores4|tv_nms|None|clean']['diff'] == 0
        x = r['summary']['alloc']
        assert x['D']['n_processes'] == 4 and x['F']['n_processes'] == 2
        assert x['D']['reuse_minus_copy']['n_above_1ms'] == 2 and x['D']['reuse_minus_copy']['n_below_minus_1ms'] == 2
        assert abs(x['F']['reuse_minus_copy']['mean']) < .05 and abs(x['F']['attack_minus_copy']['mean'] - 10) < .05


def test_missing_frame_stops():
    with tempfile.TemporaryDirectory() as t:
        try:
            run(t, drop=True)
        except SystemExit as e:
            assert 'thiếu khung' in str(e)
            return
        raise AssertionError('phải dừng khi thiếu khung')


if __name__ == '__main__':
    test_known_answers()
    test_missing_frame_stops()
    print('OK')

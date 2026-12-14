#!/usr/bin/env python3
"""LeetCode 练题提醒：按今天日期打印该做的题和漏打卡项。纯标准库，离线可用。

用法：
    python3 今日题单.py                     # 今日题单 + 漏打卡提醒
    python3 今日题单.py --weekly            # 本周复盘数据
    python3 今日题单.py --phase             # 近两周阶段复盘与薄弱点诊断
    python3 今日题单.py --date 2026-12-25    # 查看指定日期
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / '进度打卡表.csv'
SOLUTION = BASE.parent / 'solution'
START = date(2026, 12, 15)

DONE = {'已通过'}
REDO = {'需重做', '已放弃'}


def load():
    if not CSV_PATH.exists():
        raise SystemExit(f'找不到打卡表：{CSV_PATH}')
    with CSV_PATH.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def solution_path(num: str):
    for d in SOLUTION.rglob(f'{int(num):04d}.*'):
        readme = d / 'README.md'
        if readme.exists():
            return readme
    return None


def today_rows(rows, day):
    return [r for r in rows if r['日期'] == day.isoformat()]


def overdue_rows(rows, day):
    return [r for r in rows
            if r['日期'] < day.isoformat() and r['状态'].strip() in ('', '未开始')]


def streak_days(rows, day):
    """从昨天往前数，连续多少天有未完成的题。"""
    by_day = {}
    for r in rows:
        by_day.setdefault(r['日期'], []).append(r)
    n, cur = 0, day - timedelta(days=1)
    while True:
        rs = by_day.get(cur.isoformat())
        if not rs:
            break
        if all(r['状态'].strip() in DONE for r in rs):
            break
        n += 1
        cur -= timedelta(days=1)
    return n


def mastery(rows):
    """标签掌握度 = 该标签下独立完成且已通过的题数 ÷ 该标签总题数。"""
    total, ok = Counter(), Counter()
    for r in rows:
        for t in filter(None, r['标签'].split('/')):
            total[t] += 1
            if r['状态'].strip() in DONE and r['是否独立完成'].strip() == '独立':
                ok[t] += 1
    out = [(t, ok[t], total[t], ok[t] / total[t] * 100) for t in total]
    return sorted(out, key=lambda x: x[3])


def print_task(rows, day):
    print(f'== 今日题单 {day.isoformat()} ==')
    rs = today_rows(rows, day)
    if not rs:
        print('  该日期不在计划区间内。')
        return
    for r in rs:
        p = solution_path(r['题号'])
        tip = f'  题解：{p.relative_to(SOLUTION.parent)}' if p else ''
        print(f"  [{r['周次']}] {r['题号']}. {r['题目']}（{r['难度']}，{r['标签']}）{tip}")

    undone = [r for r in rs if r['状态'].strip() in ('', '未开始')]
    if undone:
        print(f'  待完成：{len(undone)} 题；完成后回填「状态 / 是否独立完成 / 错误类型 / 复盘一句话」。')
    else:
        print('  今日已完成，记得二刷标记为「需重做」的题。')

    over = overdue_rows(rows, day)
    if over:
        ids = '、'.join(f"{r['题号']}({r['日期']})" for r in over[:10])
        more = f' 等 {len(over)} 题' if len(over) > 10 else ''
        print(f'  漏打卡：{ids}{more}')
    s = streak_days(rows, day)
    if s:
        print(f'  已连续 {s} 天有未完成题，建议今天先清 1 道最简单的恢复节奏。')


def print_weekly(rows, day):
    week = None
    for r in rows:
        if r['日期'] == day.isoformat():
            week = r['周次']
            break
    if week is None:
        print('该日期不在计划区间内。')
        return
    rs = [r for r in rows if r['周次'] == week]
    done = [r for r in rs if r['状态'].strip() in DONE]
    indep = [r for r in done if r['是否独立完成'].strip() == '独立']
    hint = [r for r in done if r['是否独立完成'].strip() == '看提示']
    redo = [r for r in rs if r['状态'].strip() in REDO]
    rate = len(done) / len(rs) * 100 if rs else 0
    irate = len(indep) / len(rs) * 100 if rs else 0
    print(f'== {week} 周复盘 ==')
    print(f'  完成率：{len(done)}/{len(rs)}（{rate:.0f}%）')
    print(f'  独立完成率：{len(indep)}/{len(rs)}（{irate:.0f}%），看提示完成 {len(hint)} 题')
    if redo:
        print('  需重做：' + '、'.join(f"{r['题号']}.{r['题目']}" for r in redo))
    m = [x for x in mastery(rs) if x[2] >= 2]
    if m:
        print('  最弱标签：' + '；'.join(f'{t} {k}/{n}（{p:.0f}%）' for t, k, n, p in m[:3]))
        print('  最强标签：' + '；'.join(f'{t} {k}/{n}（{p:.0f}%）' for t, k, n, p in reversed(m[-2:])))
    print(f'  红线：完成率 <60% 或独立完成率 <50% 连续两周 → 按报告第十一节降档。')


def print_phase(rows, day):
    lo = (day - timedelta(days=13)).isoformat()
    rs = [r for r in rows if lo <= r['日期'] <= day.isoformat()]
    if not rs:
        print('近两周无计划任务。')
        return
    week = rs[-1]['周次']
    try:
        week_no = int(week[1:])
    except ValueError:
        week_no = 0
    if week_no % 2:
        print(f'== 双周诊断（{week} 不是阶段末；完整阶段复盘在 W{week_no + 1} 周日）==')
    else:
        print(f'== 阶段复盘（{week} 阶段末，{lo} ~ {day.isoformat()}）==')
    done = [r for r in rs if r['状态'].strip() in DONE]
    print(f'  题量：{len(done)}/{len(rs)}；独立完成 {sum(1 for r in done if r["是否独立完成"].strip() == "独立")} 题')
    errs = Counter(r['错误类型'].strip() for r in rs if r['错误类型'].strip())
    if errs:
        print('  错误类型分布：' + '，'.join(f'{k} {v}' for k, v in errs.most_common()))
        top, cnt = errs.most_common(1)[0]
        if cnt / max(len(rs), 1) > 0.5:
            print(f'  预警：{top} 占比超 50%，下阶段先做针对性专项再推进新题。')
    weak = [x for x in mastery(rs) if x[2] >= 2 and x[3] < 40]
    print('  掌握度 <40% 的标签：' + ('、'.join(f'{t}（{p:.0f}%）' for t, k, n, p in weak) if weak else '无'))
    print('  阶段验收：抽 2 道本阶段中等题，25 分钟内不看题解写完，两题都过再进下一阶段。')


def main():
    ap = argparse.ArgumentParser(description='LeetCode 练题提醒与复盘统计')
    ap.add_argument('--date', help='指定日期 YYYY-MM-DD，默认今天')
    ap.add_argument('--weekly', action='store_true', help='输出本周复盘数据')
    ap.add_argument('--phase', action='store_true', help='输出近两周阶段复盘数据')
    a = ap.parse_args()
    day = date.fromisoformat(a.date) if a.date else date.today()
    rows = load()

    if day < START:
        print(f'计划从 {START} 开始，该日期尚无任务。')
        return

    if a.weekly:
        print_weekly(rows, day)
    elif a.phase:
        print_phase(rows, day)
    else:
        print_task(rows, day)


if __name__ == '__main__':
    main()

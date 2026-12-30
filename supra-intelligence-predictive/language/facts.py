"""Create an archived snapshot of historical UTC offsets with two readers."""
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict
import os
import time
from zoneinfo import ZoneInfo
import json
import numpy as np

ROOT = Path(__file__).parent
TZ = Path('/usr/share/zoneinfo')
TRAIN = (1998, 2005, 2013, 2019)
DEV = (2021,)
TEST = (2000, 2010, 2015, 2024)
YEARS = TRAIN + DEV + TEST


def table(name):
    for row in (TZ/name).read_text().splitlines():
        if row and not row.startswith('#'):
            yield row.split('\t')


def snapshot():
    metadata = (TZ/'tzdata.zi').read_text().splitlines()[0]
    if metadata != '# version 2026c':
        raise RuntimeError('This reproduction requires tzdb 2026c. Use the bundled snapshot instead.')
    names = {r[0]: r[1] for r in table('iso3166.tab')}
    zones = defaultdict(list)
    for code, _, key, *_ in table('zone.tab'):
        zones[code].append(key)
    codes = sorted(c for c in zones if len(zones[c]) == 1)
    order = np.random.default_rng(472601).permutation(codes).tolist()
    rows = []
    old = os.environ.get('TZ')
    try:
        for code in order:
            key = zones[code][0]
            os.environ['TZ'] = ':' + str(TZ/key)
            time.tzset()
            with (TZ/key).open('rb') as f:
                z = ZoneInfo.from_file(f)
            minutes = []
            for year in YEARS:
                for month in (1, 7):
                    dt = datetime(year, month, 15, 12, tzinfo=timezone.utc)
                    calc = dt.astimezone(z).utcoffset().total_seconds()
                    check = time.localtime(dt.timestamp()).tm_gmtoff
                    if calc != check or calc % 60:
                        raise RuntimeError((code, year, month, calc, check))
                    minutes.append(int(calc // 60))
            rows.append([names[code], code, key, minutes])
    finally:
        if old is None:
            os.environ.pop('TZ', None)
        else:
            os.environ['TZ'] = old
        time.tzset()
    return dict(version=metadata, years=YEARS, rows=rows)


def load():
    data = json.loads((ROOT/'facts.json').read_text())
    assert tuple(data['years']) == YEARS
    return data['rows']


if __name__ == '__main__':
    data = snapshot()
    (ROOT/'facts.json').write_text(json.dumps(data, ensure_ascii=False)+'\n')
    print(len(data['rows']), 'unique region codes checked with two engines')


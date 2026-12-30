"""Optional source check. Fetch only pinned public _stats JSON, never submissions."""
from hashlib import sha1
import json
from pathlib import Path
from urllib.request import urlopen
import numpy as np
from replay_agents import ROOT, read


def check_blob(blob, expected_sha):
    digest = sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
    if digest != expected_sha:
        raise ValueError('Unexpected Git blob identifier')
    return json.loads(blob)


def verify():
    ids = (ROOT/'ids.txt').read_text().splitlines()
    entries = json.loads((ROOT/'sources.json').read_text())['models']
    _, rows = read()
    for entry in entries:
        repo = entry['repository']
        if not repo.startswith('SWE-bench-submissions/verified_20260217_'):
            raise ValueError('Unexpected data repository')
        for j, key in enumerate(('resolved', 'calls', 'cost')):
            url = f"https://raw.githubusercontent.com/{repo}/{entry['commit']}/_stats/{key}.json"
            with urlopen(url,timeout=30) as response:
                remote = check_blob(response.read(), entry['blobs'][key])
            assert sorted(remote) == ids
            values = [remote[k] for k in ids]
            np.testing.assert_array_equal(rows[entry['label']][:,j],values)
        print(entry['label'], 'verified')


if __name__ == '__main__':
    verify()

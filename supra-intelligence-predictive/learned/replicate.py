"""Repeat the full fixed study with new training, calibration and evaluation draws."""
import json
from pathlib import Path
from study import run

if __name__ == '__main__':
    Path(__file__).with_name('replication.json').write_text(json.dumps(run(10000),indent=2)+'\n')

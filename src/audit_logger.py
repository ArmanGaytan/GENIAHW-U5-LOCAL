import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class AuditLogger:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else ROOT / 'logs' / 'audit.jsonl'

    def log(self, run_id, event, **fields):
        record = {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                  'run_id': run_id, 'event': event, **fields}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open('a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + '\n')
        return record

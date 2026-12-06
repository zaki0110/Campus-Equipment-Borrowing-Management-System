import json
import os
from pathlib import Path


class JsonStore:
    def __init__(self, path, seed=None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            self.data = self._load()
        else:
            self.data = seed() if callable(seed) else list(seed or [])
            self.save()

    def _load(self):
        try:
            with self.path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def save(self):
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            with tmp.open("w", encoding="utf-8") as fh:
                json.dump(self.data, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            os.replace(tmp, self.path)
        except OSError as error:
            raise OSError(
                f"Cannot write data to {self.path}. On Vercel the filesystem is "
                "read-only; set CAMPUSEQUIP_DATA_DIR to a writable temporary directory."
            ) from error

    def all(self):
        return list(self.data)

    def find_by(self, key, value):
        return next((item for item in self.data if item.get(key) == value), None)

    def add(self, record):
        self.data.append(record)
        self.save()
        return record

    def remove(self, record):
        self.data.remove(record)
        self.save()


def next_id(records, key, prefix, width=4):
    numbers = []
    for item in records:
        value = str(item.get(key, ""))
        if value.startswith(prefix) and value[len(prefix):].isdigit():
            numbers.append(int(value[len(prefix):]))
    return f"{prefix}{max(numbers, default=0) + 1:0{width}d}"

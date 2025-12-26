from typing import Dict, Optional


class StorageNode:
    def __init__(self, name: str):
        self.name = name
        self.files: Dict[str, bytes] = {}

    def store(self, filename: str, data: bytes) -> None:
        self.files[filename] = data
        print(f"[{self.name}] Stored file: {filename}")

    def retrieve(self, filename: str) -> Optional[bytes]:
        return self.files.get(filename)

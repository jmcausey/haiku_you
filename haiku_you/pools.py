"""Shared data contract for material returned by pool recipes."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class PoolEntry:
    """One reusable word, phrase, image, idea, or relationship."""

    term: str
    kind: str = "word"
    id: str | None = None
    source: dict[str, Any] = field(default_factory=dict)
    associations: list[str] = field(default_factory=list)
    qualities: list[str] = field(default_factory=list)
    linguistic: dict[str, Any] = field(default_factory=dict)
    context: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PoolEntry":
        return cls(**data)


@dataclass(slots=True)
class Pool:
    """A named, serializable collection returned by a pool recipe."""

    pool_id: str
    entries: list[PoolEntry] = field(default_factory=list)
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
    schema_version: str = "1.0"

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "pool_id": self.pool_id,
            "description": self.description,
            "metadata": self.metadata,
            "entries": [entry.to_dict() for entry in self.entries],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Pool":
        return cls(
            pool_id=data["pool_id"],
            entries=[PoolEntry.from_dict(item) for item in data.get("entries", [])],
            description=data.get("description", ""),
            metadata=data.get("metadata", {}),
            schema_version=data.get("schema_version", "1.0"),
        )

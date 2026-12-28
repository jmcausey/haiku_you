"""Base interface for recipes that produce pools."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from haiku_you.pools import Pool


class PoolRecipe(ABC):
    """A source adapter that transforms material into a standardized Pool."""

    name: str

    @abstractmethod
    def build(self, source: str | Path, **options: Any) -> Pool:
        """Read or retrieve source material and return a reusable pool."""
        raise NotImplementedError

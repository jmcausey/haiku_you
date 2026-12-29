"""Adapt TokenRoll output into haiku_you's reusable Pool model."""

from __future__ import annotations

from collections import defaultdict

from tokenroll.models import TokenRoll

from haiku_you.pools import Pool, PoolEntry
from haiku_you.recipes.base import PoolRecipe


class TokenRollPoolRecipe(PoolRecipe):
    """Convert TokenRoll ideas and tokens without repeating source processing."""

    name = "tokenroll"

    def build(self, source: TokenRoll, **options: object) -> Pool:
        if not isinstance(source, TokenRoll):
            raise TypeError("TokenRollPoolRecipe.build() requires a TokenRoll object.")

        idea_by_id = {idea.id: idea for idea in source.ideas if idea.id}
        terms_by_idea: dict[str, list[str]] = defaultdict(list)
        for token in source.tokens:
            for idea_id in token.ideas:
                terms_by_idea[idea_id].append(token.text)

        entries: list[PoolEntry] = []
        for token in source.tokens:
            related: list[str] = []
            contexts: list[str] = []
            for idea_id in token.ideas:
                idea = idea_by_id.get(idea_id)
                if idea is not None:
                    contexts.append(idea.text)
                for term in terms_by_idea[idea_id]:
                    if term != token.text and term not in related:
                        related.append(term)

            entries.append(
                PoolEntry(
                    id=f"tokenroll:{source.name}:{token.text}",
                    term=token.text,
                    kind="word",
                    source={
                        "recipe": self.name,
                        "tokenroll": source.name,
                        "sources": list(source.sources),
                        "url": source.url,
                    },
                    associations=related,
                    linguistic={
                        "syllables_estimate": token.syllables,
                        "frequency": token.count,
                    },
                    context=contexts,
                )
            )

        return Pool(
            pool_id=str(options.get("pool_id") or source.name),
            description=f"Pool adapted from TokenRoll '{source.name}'.",
            entries=entries,
            metadata={
                "recipe": self.name,
                "tokenroll_name": source.name,
                "tokenroll_schema_version": source.schema_version,
                "tokenroll_sources": list(source.sources),
                "tokenroll_url": source.url,
                "tokenroll_metadata": dict(source.metadata),
                "ideas": [
                    {
                        "id": idea.id,
                        "text": idea.text,
                        "tokens": list(idea.tokens),
                        "source": idea.source,
                        "metadata": dict(idea.metadata),
                    }
                    for idea in source.ideas
                ],
            },
        )

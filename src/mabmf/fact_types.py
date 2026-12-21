"""Declared relation types (one value at a time per subject).

Each type has:
* a Pydantic model whose docstring Graphiti shows to its LLM when naming
  extracted relations (Graphiti's ``edge_types``);
* the side of the edge that is the fact's subject (the other side is the value);
* the kind-of-fact description used in the initial mutability prompt.

The CEO_OF and BORN_IN texts are those used in step 1, unchanged, so step-1
runs replay from their caches.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class CEO_OF(BaseModel):
    """The person is the chief executive officer (CEO) of the organization, including an interim or acting CEO."""


class BORN_IN(BaseModel):
    """The person was born in the place."""


class HEAD_COACH_OF(BaseModel):
    """The person is the head coach (manager) of the sports team, including an interim or caretaker coach."""


class CHAIRPERSON_OF(BaseModel):
    """The person is the chairperson (chair) of the organization or of its board."""


class HEAD_OF_GOVERNMENT_OF(BaseModel):
    """The person is the head of government of the country, such as its prime minister, including an acting one."""


class HEAD_OF_STATE_OF(BaseModel):
    """The person is the head of state of the country, such as its president or monarch, including an acting one."""


class CAPITAL_OF(BaseModel):
    """The city is the capital of the country."""


@dataclass(frozen=True)
class FactType:
    subject_side: str  # "source" or "target"
    description: str   # kind of fact, for the mutability prompt


FACT_TYPES: dict[str, FactType] = {
    "CEO_OF": FactType("target", "chief executive officer (CEO) of the organization"),
    "BORN_IN": FactType("source", "place of birth of the person"),
    "HEAD_COACH_OF": FactType("target", "head coach of the sports team"),
    "CHAIRPERSON_OF": FactType("target", "chairperson of the organization"),
    "HEAD_OF_GOVERNMENT_OF": FactType("target", "head of government of the country"),
    "HEAD_OF_STATE_OF": FactType("target", "head of state of the country"),
    "CAPITAL_OF": FactType("target", "capital city of the country"),
}

EDGE_TYPES: dict[str, type[BaseModel]] = {
    "CEO_OF": CEO_OF, "BORN_IN": BORN_IN, "HEAD_COACH_OF": HEAD_COACH_OF, "CHAIRPERSON_OF": CHAIRPERSON_OF,
    "HEAD_OF_GOVERNMENT_OF": HEAD_OF_GOVERNMENT_OF, "HEAD_OF_STATE_OF": HEAD_OF_STATE_OF, "CAPITAL_OF": CAPITAL_OF,
}

# Wikidata property of each type (step-2 data)
WIKIDATA: dict[str, str] = {
    "P169": "CEO_OF", "P19": "BORN_IN", "P286": "HEAD_COACH_OF", "P488": "CHAIRPERSON_OF",
    "P6": "HEAD_OF_GOVERNMENT_OF", "P35": "HEAD_OF_STATE_OF", "P36": "CAPITAL_OF",
}

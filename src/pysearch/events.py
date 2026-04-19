from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from .models import SearchElement


class EventType(Enum):
    EXPLORING = "EXPLORING"
    MATCH = "MATCH"
    START = "START"
    END = "END"


@dataclass(frozen=True)
class SearchEngineEvent:
    type: EventType
    element: SearchElement


class SearchEngineListener(Protocol):
    def new_message(self, event: SearchEngineEvent) -> None:
        ...

"""Attack simulation Pydantic schemas."""

from typing import List
from pydantic import BaseModel


class AttackPathSchema(BaseModel):
    path_id: int
    nodes: List[str]
    entry_node: str
    target_node: str
    length: int
    weight: float


class AttackSimulationResponse(BaseModel):
    topology_id: str
    num_paths: int
    paths: List[AttackPathSchema]

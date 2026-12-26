"""Topology Pydantic schemas."""

from typing import List, Optional
from pydantic import BaseModel, Field


class NodeSchema(BaseModel):
    id: str
    label: str
    degree: int
    role: str = "normal"  # "normal", "entry", "target"
    d_v: float = Field(..., ge=0.0, le=1.0)


class EdgeSchema(BaseModel):
    source: str
    target: str
    weight: float = 1.0


class TopologyGenerateRequest(BaseModel):
    num_nodes: int = Field(50, ge=5, le=500, description="Total nodes in synthetic network")
    seed: int = Field(42, description="Random seed for reproducibility")
    graph_type: str = Field("barabasi_albert", description="Graph model: barabasi_albert, watts_strogatz, erdos_renyi")
    m: int = Field(2, ge=1, le=10, description="Attachment parameter for scale-free graph")


class TopologyResponse(BaseModel):
    id: str
    name: str
    num_nodes: int
    num_edges: int
    graph_type: str
    nodes: List[NodeSchema]
    edges: List[EdgeSchema]
    entry_nodes: List[str]
    target_nodes: List[str]

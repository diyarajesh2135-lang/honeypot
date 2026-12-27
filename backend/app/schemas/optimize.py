"""Optimization and baseline comparison Pydantic schemas."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class OptimizationRequest(BaseModel):
    topology_id: str
    budget: int = Field(5, ge=1, description="Number of honeypots to deploy")
    population_size: int = Field(50, ge=10, le=200, description="GA population size")
    generations: int = Field(50, ge=5, le=300, description="Generations to evolve")
    mutation_rate: float = Field(0.05, ge=0.001, le=0.5, description="Bit flip probability")
    crossover_rate: float = Field(0.8, ge=0.1, le=1.0, description="Crossover probability")
    seed: int = Field(42, description="Random seed")
    cost_budget: Optional[float] = Field(
        None, ge=1, le=1000,
        description="Constrained mode: total deployment cost allowed (node costs 1-5). Overrides `budget`.",
    )
    overlap_penalty: float = Field(0.0, ge=0.0, le=1.0, description="Weakening of adjacent honeypots (constrained mode)")
    local_search: bool = Field(False, description="Refine each generation's best with add/drop/swap hill climbing")
    seed_with_greedy: bool = Field(False, description="Inject the greedy solution into the initial population")


class FitnessHistoryItem(BaseModel):
    generation: int
    best_fitness: float
    avg_fitness: float


class OptimizationResponse(BaseModel):
    experiment_id: str
    topology_id: str
    algorithm: str
    budget: int
    best_fitness: float
    best_placement: List[str]
    fitness_history: List[FitnessHistoryItem]
    baseline_comparison: Optional[Dict[str, Any]] = None
    parameters: Dict[str, Any]
    node_costs: Optional[Dict[str, float]] = None


class BaselineRunRequest(BaseModel):
    topology_id: str
    budget: int = Field(5, ge=1)
    method: str = Field("all", description="'random', 'degree', 'betweenness', 'greedy', 'exact' or 'all'")
    num_trials: int = Field(100, ge=10, le=500)
    seed: int = Field(42)


class BaselineRunResponse(BaseModel):
    topology_id: str
    budget: int
    method: str
    results: Dict[str, Any]

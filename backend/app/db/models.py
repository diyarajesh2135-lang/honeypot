"""SQLAlchemy database models for Honeypot Placement experiments."""

from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime
from app.db.session import Base


class TopologyModel(Base):
    """Stores generated network topologies and node attributes."""

    __tablename__ = "topologies"

    id = Column(String(36), primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    num_nodes = Column(Integer, nullable=False)
    num_edges = Column(Integer, nullable=False)
    graph_type = Column(String(64), nullable=False, default="barabasi_albert")
    graph_json = Column(Text, nullable=False)  # Full serialized graph structure
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ExperimentModel(Base):
    """Stores GA optimization results, baselines, and convergence telemetry."""

    __tablename__ = "experiments"

    id = Column(String(36), primary_key=True, index=True)
    topology_id = Column(String(36), nullable=False, index=True)
    algorithm = Column(String(64), nullable=False, default="GA")
    budget = Column(Integer, nullable=False)
    params_json = Column(Text, nullable=False)  # Hyperparameters (pop_size, gens, etc.)
    best_placement = Column(Text, nullable=False)  # JSON list of honeypot node IDs
    best_fitness = Column(Float, nullable=False)
    fitness_history = Column(Text, nullable=False)  # JSON list of best fitness per gen
    baseline_comparison = Column(Text, nullable=True)  # JSON dict of baseline results
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

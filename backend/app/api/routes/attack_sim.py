"""Attack path simulation API endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import TopologyModel
from app.schemas.attack_sim import AttackSimulationResponse
from app.core.attack_simulation import simulate_attack_paths

router = APIRouter(prefix="/api/attack-simulation", tags=["Attack Simulation"])


@router.get("/{topology_id}", response_model=AttackSimulationResponse)
def get_attack_simulation(
    topology_id: str,
    num_paths: int = 12,
    seed: int = 42,
    db: Session = Depends(get_db),
):
    """Generates and returns simulated attacker lateral-movement paths for a topology."""
    db_topo = db.query(TopologyModel).filter(TopologyModel.id == topology_id).first()
    if not db_topo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topology with ID '{topology_id}' not found.",
        )

    topology_data = json.loads(db_topo.graph_json)

    try:
        paths = simulate_attack_paths(
            topology_data=topology_data,
            num_paths=num_paths,
            seed=seed,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to simulate attack paths: {str(exc)}",
        )

    return {
        "topology_id": topology_id,
        "num_paths": len(paths),
        "paths": paths,
    }

"""Network topology API endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import TopologyModel
from app.schemas.topology import TopologyGenerateRequest, TopologyResponse
from app.core.network_topology import generate_synthetic_network

router = APIRouter(prefix="/api/topology", tags=["Topology"])


@router.post("/generate", response_model=TopologyResponse, status_code=status.HTTP_201_CREATED)
def generate_topology(req: TopologyGenerateRequest, db: Session = Depends(get_db)):
    """Generates a synthetic network topology, assigns d_v capabilities, and persists to DB."""
    try:
        topo_data = generate_synthetic_network(
            num_nodes=req.num_nodes,
            graph_type=req.graph_type,
            seed=req.seed,
            m=req.m,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to generate network topology: {str(exc)}",
        )

    # Persist in database
    db_topo = TopologyModel(
        id=topo_data["id"],
        name=topo_data["name"],
        num_nodes=topo_data["num_nodes"],
        num_edges=topo_data["num_edges"],
        graph_type=topo_data["graph_type"],
        graph_json=json.dumps(topo_data),
    )
    db.add(db_topo)
    db.commit()
    db.refresh(db_topo)

    return topo_data


@router.get("/{topology_id}", response_model=TopologyResponse)
def get_topology(topology_id: str, db: Session = Depends(get_db)):
    """Retrieves a previously generated topology by ID."""
    db_topo = db.query(TopologyModel).filter(TopologyModel.id == topology_id).first()
    if not db_topo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topology with ID '{topology_id}' not found.",
        )
    return json.loads(db_topo.graph_json)

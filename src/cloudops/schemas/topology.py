from pydantic import BaseModel


class TopologyNode(BaseModel):
    id: str
    label: str
    kind: str
    status: str = "Draft"


class TopologyEdge(BaseModel):
    source: str
    target: str


class TopologyGraph(BaseModel):
    nodes: list[TopologyNode]
    edges: list[TopologyEdge]

from typing import TypedDict

from cloudops.schemas.infrastructure import InfraSpec
from cloudops.schemas.topology import TopologyGraph


class WorkflowState(TypedDict, total=False):
    request: str
    spec: InfraSpec
    provider_services: dict[str, list[str]]
    topology: TopologyGraph

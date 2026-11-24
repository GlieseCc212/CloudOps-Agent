from cloudops.providers.catalog import AWS, AZURE, GCP
from cloudops.schemas.infrastructure import InfraSpec
from cloudops.schemas.topology import TopologyEdge, TopologyGraph, TopologyNode


def map_providers(spec: InfraSpec) -> dict[str, list[str]]:
    return {provider.name: provider.map_services(spec) for provider in (AWS, AZURE, GCP)}


def build_topology(spec: InfraSpec) -> TopologyGraph:
    nodes = [TopologyNode(id="internet", label="Internet", kind="ingress"), TopologyNode(id="alb", label="HTTPS Load Balancer", kind="load_balancer"), TopologyNode(id="app", label=spec.application or "Application", kind="compute")]
    edges = [TopologyEdge(source="internet", target="alb"), TopologyEdge(source="alb", target="app")]
    if spec.database:
        nodes.append(TopologyNode(id="database", label=f"Private {spec.database}", kind="database"))
        edges.append(TopologyEdge(source="app", target="database"))
    return TopologyGraph(nodes=nodes, edges=edges)

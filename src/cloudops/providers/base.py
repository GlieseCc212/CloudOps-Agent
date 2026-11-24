from abc import ABC, abstractmethod

from cloudops.schemas.infrastructure import InfraSpec


class ProviderAdapter(ABC):
    name: str

    @abstractmethod
    def map_services(self, spec: InfraSpec) -> list[str]: ...

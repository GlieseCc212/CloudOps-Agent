from dataclasses import dataclass


@dataclass
class ApprovalState:
    architecture_approved: bool = False
    deployment_approved: bool = False

    def approve_architecture(self) -> None:
        self.architecture_approved = True

    def approve_deployment(self) -> None:
        if not self.architecture_approved:
            raise ValueError("Architecture approval is required before deployment approval.")
        self.deployment_approved = True

from pydantic import BaseModel, Field


class ClarifyingQuestion(BaseModel):
    field: str
    question: str


class InfraSpec(BaseModel):
    application: str | None = None
    containerized: bool | None = None
    database: str | None = None
    expected_users_per_day: int | None = Field(default=None, ge=1)
    budget_monthly_usd: float | None = Field(default=None, ge=0)
    security_level: str | None = None
    availability: str | None = None

    def missing_questions(self) -> list[ClarifyingQuestion]:
        questions: list[ClarifyingQuestion] = []
        if not self.application:
            questions.append(ClarifyingQuestion(field="application", question="What application framework or runtime are you deploying?"))
        if self.expected_users_per_day is None:
            questions.append(ClarifyingQuestion(field="expected_users_per_day", question="Roughly how many users or requests do you expect per day?"))
        if self.budget_monthly_usd is None:
            questions.append(ClarifyingQuestion(field="budget_monthly_usd", question="What monthly budget should the plan target?"))
        return questions

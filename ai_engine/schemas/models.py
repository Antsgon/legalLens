from pydantic import BaseModel, Field


class AnalisisResultado(BaseModel):
    texto_extraido: str = Field(default="")
    entidades: dict = Field(default_factory=dict)
    puntos_clave: list[str] = Field(default_factory=list)
    banderas_rojas: list[str] = Field(default_factory=list)
    riesgo_total: str = Field(default="Sin evaluar")


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    llm_provider: str
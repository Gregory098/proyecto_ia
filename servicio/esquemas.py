"""Contrato del servicio: qué entra y qué sale (modelos de Pydantic).

Las materias y urgencias son las mismas de src/triage_lex.py (Gate 1).
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Materia = Literal[
    "civil", "laboral", "tributario", "ley_karin", "familia", "penal", "otra"
]
Urgencia = Literal["baja", "media", "alta"]
TipoCliente = Literal["persona", "empresa"]


class CasoEntrada(BaseModel):
    # Quita los espacios de los extremos: un relato de solo espacios queda
    # vacío y se rechaza con 422.
    model_config = ConfigDict(str_strip_whitespace=True)

    relato: str = Field(
        min_length=10,
        max_length=5000,
        description="Relato del caso con las palabras del cliente "
        "(entre 10 y 5000 caracteres).",
        examples=["Me despidieron sin carta de aviso y no me pagaron el finiquito"],
    )
    tipo_cliente: TipoCliente = Field(
        description="Tipo de cliente: 'persona' o 'empresa'.",
        examples=["persona"],
    )


class CasoRespuesta(BaseModel):
    caso_id: str = Field(description="Identificador del caso, por ejemplo CASO-0001.")
    materia: Materia = Field(description="Materia jurídica probable del caso.")
    urgencia: Urgencia = Field(description="Urgencia estimada: baja, media o alta.")
    resumen: str = Field(description="Resumen breve de los hechos.")
    orientacion_provisoria: str = Field(
        description="Orientación general, no definitiva."
    )
    fuentes: list[str] = Field(
        description="Documentos del corpus que respaldan la orientación; "
        "vacía si no hay ninguno pertinente."
    )
    advertencia: str = Field(
        description="Aviso de que un abogado debe confirmar la orientación."
    )
    estado: Literal["pendiente_revision_abogado"] = Field(
        description="Estado del caso: siempre pendiente de revisión de un abogado."
    )


class CasoRegistrado(BaseModel):
    caso_id: str = Field(description="Identificador del caso.")
    estado: str = Field(description="Estado actual del caso.")
    materia: Materia = Field(description="Materia jurídica probable.")
    urgencia: Urgencia = Field(description="Urgencia estimada.")
    fecha: str = Field(description="Fecha y hora de registro (UTC).")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )

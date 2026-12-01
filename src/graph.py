"""Grafo de vínculos persona/empresa y detección de conflictos (MVP)."""

from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class Node:
    rut: str
    kind: str  # "persona" | "empresa"


@dataclass
class Edge:
    src: str  # rut del sujeto
    dst: str  # rut de la contraparte
    tipo: str  # "socio" | "director" | "pariente" | "cónyuge"


@dataclass
class Conflict:
    tipo: str  # "socio_director", "pariente"
    empresa_rut: str
    persona_rut: str
    score: float  # 0..1


class Graph:
    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []

    def add_node(self, rut: str, kind: str) -> None:
        self.nodes[rut] = Node(rut=rut, kind=kind)

    def add_edge(self, src: str, dst: str, tipo: str) -> None:
        self.edges.append(Edge(src=src, dst=dst, tipo=tipo))

    def detect_conflicts(self, empresa_rut: str, decision_rut: str) -> List[Conflict]:
        """Detecta si alguien vinculado a la empresa tiene vínculo con quien decide."""
        result: List[Conflict] = []

        for e in self.edges:
            if e.dst != empresa_rut:
                continue
            if e.tipo in ("socio", "director"):
                result.append(
                    Conflict(
                        tipo=f"vínculo_{e.tipo}",
                        empresa_rut=empresa_rut,
                        persona_rut=e.src,
                        score=0.7,
                    )
                )
            if e.tipo in ("pariente", "cónyuge"):
                result.append(
                    Conflict(
                        tipo=f"vínculo_{e.tipo}",
                        empresa_rut=empresa_rut,
                        persona_rut=e.src,
                        score=0.8,
                    )
                )

        return result

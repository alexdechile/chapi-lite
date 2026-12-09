"""Grafo de vínculos persona/empresa y detección de conflictos de interés."""

from dataclasses import dataclass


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
    tipo: str
    empresa_rut: str
    persona_rut: str
    score: float  # 0..1


class Graph:
    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []

    def add_node(self, rut: str, kind: str) -> None:
        self.nodes[rut] = Node(rut=rut, kind=kind)

    def add_edge(self, src: str, dst: str, tipo: str) -> None:
        self.edges.append(Edge(src=src, dst=dst, tipo=tipo))

    def _neighbors(self, rut: str) -> list[tuple[str, str]]:
        """Retorna pares (otro_rut, tipo) conectados en cualquier dirección."""
        out: list[tuple[str, str]] = []
        for e in self.edges:
            if e.src == rut:
                out.append((e.dst, e.tipo))
            elif e.dst == rut:
                out.append((e.src, e.tipo))
        return out

    def detect_conflicts(self, empresa_rut: str, decision_rut: str) -> list[Conflict]:
        """Detecta si quien decide (decision_rut) tiene vínculo directo o indirecto con empresa_rut."""
        result: list[Conflict] = []
        seen: set[tuple[str, str]] = set()

        empresa_links = [e for e in self.edges if e.dst == empresa_rut or e.src == empresa_rut]
        decision_neighbors = dict(self._neighbors(decision_rut))

        for e in empresa_links:
            persona = e.src if e.dst == empresa_rut else e.dst

            # 1. Conflicto directo: quien decide está vinculado directamente a la empresa
            if persona == decision_rut:
                key = (f"directo_{e.tipo}", persona)
                if key not in seen:
                    seen.add(key)
                    result.append(
                        Conflict(
                            tipo=f"directo_{e.tipo}",
                            empresa_rut=empresa_rut,
                            persona_rut=persona,
                            score=0.9 if e.tipo in ("socio", "director") else 0.7,
                        )
                    )
                continue

            # 2. Conflicto indirecto: persona vinculada a la empresa tiene vínculo con decision_rut
            rel_with_decision = decision_neighbors.get(persona)
            if rel_with_decision is not None:
                tipo = f"indirecto_{e.tipo}_{rel_with_decision}"
                key = (tipo, persona)
                if key not in seen:
                    seen.add(key)
                    score = 0.8 if rel_with_decision in ("pariente", "cónyuge") else 0.7
                    result.append(
                        Conflict(
                            tipo=tipo,
                            empresa_rut=empresa_rut,
                            persona_rut=persona,
                            score=score,
                        )
                    )

        return result

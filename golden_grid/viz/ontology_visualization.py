"""
Visualization tools for Golden Grid Ontology

This module provides visualization capabilities for the ontology structure,
data flow, and relationships between components.
"""

from typing import Any, Dict, List, Type, Union, get_args, get_origin

from pydantic import BaseModel


class OntologyVisualizer:
  """Visualize Pydantic models and their relationships"""

  @staticmethod
  def create_class_diagram(models: List[Type[BaseModel]], output_file: str = "ontology_diagram"):
    """Create UML-style class diagram using graphviz"""
    import graphviz

    dot = graphviz.Digraph(comment="Golden Grid Ontology", graph_attr={"rankdir": "TB", "splines": "ortho"})
    dot.attr("node", shape="record", style="filled", fillcolor="lightblue")

    relationships = []
    for model in models:
      fields = []
      for field_name, field_info in model.model_fields.items():
        field_type = field_info.annotation

        def type_to_str(tp) -> str:
          try:
            origin = get_origin(tp)
            args = get_args(tp)
            if origin is None:
              if isinstance(tp, type):
                return tp.__name__
              return str(tp).replace("typing.", "")
            if origin is Union:
              non_none = [a for a in args if a is not type(None)]
              if len(non_none) == 1 and len(args) == 2:
                return f"Optional[{type_to_str(non_none[0])}]"
              return "Union[" + ", ".join(type_to_str(a) for a in args) + "]"
            origin_name = getattr(origin, "__name__", str(origin).replace("typing.", ""))
            if args:
              return f"{origin_name}[{', '.join(type_to_str(a) for a in args)}]"
            return origin_name
          except Exception:
            return str(tp)

        type_str = type_to_str(field_type)

        if field_name == "timestamps":
          type_str = "List[datetime]"
        elif field_name == "values":
          type_str = "List[float]"
        elif field_name in ["start", "end", "created_at", "updated_at", "peak_demand_time"]:
          type_str = "datetime"
        elif field_name.endswith("_kwh") or field_name.endswith("_kw"):
          type_str = "float (kWh)" if field_name.endswith("_kwh") else "float (kW)"
        elif field_name == "completeness" or field_name == "data_completeness":
          type_str = "float (0-1)"
        elif field_name == "monthly_totals":
          type_str = "Dict[month, metrics]"
        elif field_name == "hourly_profile":
          type_str = "List[hourly_data]"

        if field_name.endswith("_id") or field_name.endswith("_ids") or "UUID" in type_str:
          relationships.append((model.__name__, field_name))

        fields.append(f"{field_name}: {type_str}")

      descriptions = {
        "RawIntervals": "Raw meter/sensor data",
        "CleanIntervals": "Validated & standardized intervals",
        "TransformIntervals": "Disaggregated load components",
        "OntologyIntervals": "Annual aggregated metrics",
      }

      desc = descriptions.get(model.__name__, model.__name__)
      label = "{" + f"{model.__name__}|{desc}|" + "\\l".join(fields) + "\\l}"
      dot.node(model.__name__, label)

    for source, field in relationships:
      if field == "raw_id":
        dot.edge(source, "RawIntervals", xlabel=field, style="dashed", color="darkgreen", fontcolor="darkgreen")
      elif field == "clean_id":
        dot.edge(source, "CleanIntervals", xlabel=field, style="dashed", color="darkgreen", fontcolor="darkgreen")
      elif field == "transform_ids":
        dot.edge(
          source,
          "TransformIntervals",
          xlabel="lineage\\n(transform_ids)",
          style="bold",
          color="red",
          fontcolor="red",
          penwidth="2",
        )

    try:
      dot.render(output_file, format="png", cleanup=True)
    except Exception as e:
      print(f"Warning: Graphviz rendering failed ({e}). Skipping class diagram PNG.")
    return dot


class DataFlowVisualizer:
  @staticmethod
  def create_flow_diagram(output_file: str = "data_flow"):
    import graphviz

    dot = graphviz.Digraph(comment="Data Flow", graph_attr={"rankdir": "LR"})
    stages = [
      ("Raw Data", "lightcoral", ["Utility API", "Green Button", "DER API"]),
      ("Clean Data", "lightblue", ["Normalized", "Interpolated", "Validated"]),
      ("Transform Data", "lightgreen", ["Calculated Metrics", "AC/DC Conversion", "Load Types"]),
      ("Ontology", "gold", ["Aggregated", "Financial Metrics", "Complete View"]),
    ]
    for i, (stage, color, details) in enumerate(stages):
      with dot.subgraph(name=f"cluster_{i}") as c:
        c.attr(label=stage, style="filled", fillcolor=color)
        for j, detail in enumerate(details):
          node_id = f"{stage}_{j}"
          c.node(node_id, detail, shape="box")
    for i in range(len(stages) - 1):
      for j in range(len(stages[i][2])):
        source = f"{stages[i][0]}_{j}"
        target = f"{stages[i + 1][0]}_0"
        dot.edge(source, target)
    try:
      dot.render(output_file, format="png", cleanup=True)
    except Exception as e:
      print(f"Warning: Graphviz rendering failed ({e}). Skipping data flow PNG.")
    return dot


class NetworkGraphVisualizer:
  @staticmethod
  def create_ontology_network(models: List[Type[BaseModel]], output_file: str = "ontology_network"):
    """Generate a hierarchical, clustered diagram using Graphviz.

    - Each model is a cluster containing the class node (top) and its fields (below).
    - Clusters are ordered Raw → Clean → Transform → Ontology and laid out top-to-bottom.
    - Edges go from the class node down to its fields; pipeline edges connect class nodes.
    """

    try:
      import graphviz

      dot = graphviz.Digraph(
        comment="Ontology Network",
        engine="dot",
        graph_attr={
          "rankdir": "TB",
          "splines": "ortho",
          "compound": "true",
          "ranksep": "0.8",
          "nodesep": "0.4",
          "pad": "0.1",
          "overlap": "false",
        },
      )

      # Determine module order
      desired_order = ["RawIntervals", "CleanIntervals", "TransformIntervals", "OntologyIntervals"]
      class_names = [m.__name__ for m in models]
      ordered = [c for c in desired_order if c in class_names]
      ordered += [c for c in class_names if c not in ordered]

      # Build clusters
      class_style = dict(shape="ellipse", style="filled", fillcolor="lightblue")
      field_style = dict(shape="box", style="rounded,filled", fillcolor="#E8F5E9")

      cluster_colors = {
        "RawIntervals": "#FDE2E4",
        "CleanIntervals": "#E3F2FD",
        "TransformIntervals": "#E8F5E9",
        "OntologyIntervals": "#FFF8E1",
      }

      for cname in ordered:
        model = next(m for m in models if m.__name__ == cname)
        with dot.subgraph(name=f"cluster_{cname}") as c:
          c.attr(
            label=cname,
            style="rounded,filled",
            color="#A0C4FF",
            fillcolor=cluster_colors.get(cname, "#F5F5F5"),
            margin="8",
          )
          # Class node
          c.node(cname, cname, **class_style)
          # Compact field list node
          max_fields = 20
          fnames = sorted(model.model_fields.keys())
          display = fnames[:max_fields]
          more = len(fnames) - len(display)
          field_label_lines = ["fields:"] + [f"- {f}" for f in display]
          if more > 0:
            field_label_lines.append(f"… (+{more} more)")
          field_node_id = f"{cname}.__fields__"
          c.node(field_node_id, "\n".join(field_label_lines), **field_style)
          c.edge(cname, field_node_id, arrowsize="0.6", color="#666666", minlen="1")

      # Pipeline edges between classes to enforce ordering
      for i in range(len(ordered) - 1):
        a, b = ordered[i], ordered[i + 1]
        dot.edge(a, b, color="#333333", penwidth="2")

      # Neat lineage edges across clusters using ltail/lhead
      if "CleanIntervals" in ordered and "RawIntervals" in ordered:
        dot.edge(
          "CleanIntervals",
          "RawIntervals",
          xlabel="raw_id",
          style="dashed",
          color="darkgreen",
          ltail="cluster_CleanIntervals",
          lhead="cluster_RawIntervals",
        )

      if "TransformIntervals" in ordered and "CleanIntervals" in ordered:
        dot.edge(
          "TransformIntervals",
          "CleanIntervals",
          xlabel="clean_id",
          style="dashed",
          color="darkgreen",
          ltail="cluster_TransformIntervals",
          lhead="cluster_CleanIntervals",
        )

      if "OntologyIntervals" in ordered and "TransformIntervals" in ordered:
        dot.edge(
          "OntologyIntervals",
          "TransformIntervals",
          xlabel="transform_ids",
          style="bold",
          color="red",
          ltail="cluster_OntologyIntervals",
          lhead="cluster_TransformIntervals",
        )

      # Render
      dot.render(output_file, format="png", cleanup=True)
    except Exception as e:
      # Fallback: use the previous Matplotlib layout if Graphviz fails
      print(f"Warning: Graphviz cluster render failed ({e}). Falling back to Matplotlib layout.")
      # Minimal fallback: keep previous behavior but without clusters
      import matplotlib.pyplot as plt
      import networkx as nx

      G = nx.DiGraph()
      for model in models:
        G.add_node(model.__name__, type="class")
        for field_name, _ in model.model_fields.items():
          field_node = f"{model.__name__}.{field_name}"
          G.add_node(field_node, type="field")
          G.add_edge(model.__name__, field_node)
      pos = nx.spring_layout(G, k=2, iterations=50)
      plt.figure(figsize=(15, 10))
      class_nodes = [n for n, d in G.nodes(data=True) if d.get("type") == "class"]
      field_nodes = [n for n, d in G.nodes(data=True) if d.get("type") == "field"]
      nx.draw_networkx_nodes(G, pos, nodelist=class_nodes, node_color="lightblue", node_size=3000, alpha=0.9)
      nx.draw_networkx_nodes(G, pos, nodelist=field_nodes, node_color="lightgreen", node_size=1000, alpha=0.7)
      nx.draw_networkx_edges(G, pos, alpha=0.5, arrows=True)
      nx.draw_networkx_labels(G, pos, font_size=8)
      plt.title("Golden Grid Ontology Network")
      plt.axis("off")
      plt.tight_layout()
      plt.savefig(output_file, dpi=300, bbox_inches="tight")
      plt.close()


class PyreverseDiagram:
  @staticmethod
  def generate_uml(module_path: str, output_dir: str = "."):
    import subprocess

    cmd = ["pyreverse", "-o", "png", "-p", "GoldenGrid", "--output-directory", output_dir, module_path]
    subprocess.run(cmd)
    print(f"UML diagram generated in {output_dir}")


class MermaidDiagramGenerator:
  @staticmethod
  def create_class_diagram(models: List[Type[BaseModel]]) -> str:
    mermaid = ["```mermaid", "classDiagram"]
    for model in models:
      mermaid.append(f"    class {model.__name__} {{")
      for field_name, field_info in model.model_fields.items():
        field_type = field_info.annotation
        type_name = getattr(field_type, "__name__", str(field_type))
        mermaid.append(f"        +{type_name} {field_name}")
      mermaid.append("    }")
    mermaid.extend(
      [
        "    RawIntervals <|-- CleanIntervals : references",
        "    CleanIntervals <|-- TransformIntervals : references",
        "    OntologyIntervals --> TransformIntervals : lineage (transform_ids)",
      ]
    )
    mermaid.append("```")
    return "\n".join(mermaid)


class ERDiagramGenerator:
  @staticmethod
  def create_er_diagram(models: List[Type[BaseModel]]) -> str:
    puml = ["@startuml", "!define ENTITY entity", "!define TABLE(x) entity x <<table>>"]
    for model in models:
      puml.append(f"TABLE({model.__name__}) {{")
      puml.append("    *id : UUID <<PK>>")
      # Support both Pydantic v2 and v1 field APIs
      fields_map: Dict[str, Any]
      model_fields = getattr(model, "model_fields", None)
      if model_fields is not None:
        fields_map = model_fields
        for field_name, field_info in fields_map.items():
          if field_name != "id":
            required = "" if getattr(field_info, "is_required", lambda: False)() else "?"
            annotation = getattr(field_info, "annotation", Any)
            type_name = getattr(annotation, "__name__", str(annotation))
            puml.append(f"    {required}{field_name} : {type_name}")
      else:
        fields_map = getattr(model, "__fields__", {})
        for field_name, field_info in fields_map.items():
          if field_name != "id":
            required = "" if getattr(field_info, "required", False) else "?"
            t = getattr(field_info, "type_", Any)
            type_name = getattr(t, "__name__", str(t))
            puml.append(f"    {required}{field_name} : {type_name}")
      puml.append("}")
      puml.append("")
    puml.extend(
      [
        'RawIntervals ||--o{ CleanIntervals : "cleaned from"',
        'CleanIntervals ||--o{ TransformIntervals : "transformed from"',
        'TransformIntervals }o--|| OntologyIntervals : "aggregated into"',
      ]
    )
    puml.append("@enduml")
    return "\n".join(puml)


class InteractiveDiagramGenerator:
  @staticmethod
  def create_sankey_diagram(data_flow: Dict[str, List[tuple]]):
    import plotly.graph_objects as go

    labels = ["Raw API", "Raw GB", "Raw DER", "Clean", "Transform", "Ontology"]
    source = [0, 1, 2, 3, 3, 4]
    target = [3, 3, 3, 4, 4, 5]
    value = [100, 50, 150, 100, 200, 300]

    fig = go.Figure(
      data=[
        go.Sankey(
          node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=labels,
            color=["red", "red", "red", "blue", "green", "gold"],
          ),
          link=dict(source=source, target=target, value=value),
        )
      ]
    )
    fig.update_layout(title_text="Golden Grid Data Flow", font_size=10)
    return fig


def visualize_ontology():
  """Generate all visualizations"""
  from golden_grid.home.intervals import CleanIntervals, OntologyIntervals, RawIntervals, TransformIntervals

  models = [RawIntervals, CleanIntervals, TransformIntervals, OntologyIntervals]
  OntologyVisualizer.create_class_diagram(models, "ontology_classes")
  DataFlowVisualizer.create_flow_diagram("data_flow")
  NetworkGraphVisualizer.create_ontology_network(models)
  mermaid = MermaidDiagramGenerator.create_class_diagram(models)
  print("Mermaid Diagram:")
  print(mermaid)
  print("\nVisualizations generated!")


if __name__ == "__main__":
  visualize_ontology()

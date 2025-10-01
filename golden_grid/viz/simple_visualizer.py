"""
Simple visualization using erdantic - automatic ER diagrams from Pydantic models.
"""


def generate_erdantic_diagram():
  """Generate ER diagram using erdantic"""
  try:
    import erdantic as erd
    from golden_grid.home.intervals import RawIntervals, CleanIntervals, TransformIntervals, OntologyIntervals
    from golden_grid.home.account import OntologyAccount

    diagram = erd.create(RawIntervals, CleanIntervals, TransformIntervals, OntologyIntervals, OntologyAccount)
    diagram.draw("golden_grid_er_diagram.png")
    diagram.draw("golden_grid_er_diagram.svg")
    diagram.draw("golden_grid_er_diagram.dot")
    print("ER diagrams generated!")
  except ImportError:
    print("Please install erdantic: pip install erdantic")


def generate_simple_ascii_diagram():
  """Generate ASCII representation of the ontology"""
  diagram = """
    Golden Grid Ontology Data Flow
    ==============================

    ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
    │   Raw Sources   │     │   Raw Sources   │     │   Raw Sources   │
    │  Utility API    │     │  Green Button   │     │    DER API      │
    └────────┬────────┘     └────────┬────────┘     └────────┬────────┘
             │                       │                       │
             └───────────────────────┴───────────────────────┘
                                     │
                                     ▼
                          ┌─────────────────────┐
                          │   RawIntervals      │
                          │   - source data     │
                          │   - timestamps      │
                          │   - values (nulls)  │
                          └──────────┬──────────┘
                                     │
                                     ▼
                          ┌─────────────────────┐
                          │   CleanIntervals    │
                          │   - normalized      │
                          │   - interpolated    │
                          │   - quality metrics │
                          └──────────┬──────────┘
                                     │
                                     ▼
                          ┌─────────────────────┐
                          │ TransformIntervals  │
                          │   - AC/DC convert   │
                          │   - site/home load  │
                          │   - generation      │
                          └──────────┬──────────┘
                                     │
                                     ▼
                          ┌─────────────────────┐
                          │ OntologyIntervals   │
                          │   - aggregated      │
                          │   - financial       │
                          │   - complete view   │
                          └─────────────────────┘
    """
  print(diagram)


def generate_pydantic_to_mermaid():
  """Generate Mermaid diagram that can be rendered in Markdown"""

  mermaid = """
```mermaid
graph TB
    subgraph "Data Sources"
        UA[Utility API]
        GB[Green Button]
        DA[DER API]
    end

    subgraph "Raw Layer"
        RI[RawIntervals<br/>- account_id<br/>- source<br/>- values<br/>- metadata]
    end

    subgraph "Clean Layer"
        CI[CleanIntervals<br/>- raw_id ref<br/>- normalized values<br/>- quality metrics]
    end

    subgraph "Transform Layer"
        TI[TransformIntervals<br/>- clean_id ref<br/>- calculated metrics<br/>- AC/DC conversion]
    end

    subgraph "Ontology Layer"
        OI[OntologyIntervals<br/>- transform_ids<br/>- aggregated data<br/>- financial metrics]
    end

    UA --> RI
    GB --> RI
    DA --> RI
    RI --> CI
    CI --> TI
    TI --> OI

    style RI fill:#f9f,stroke:#333,stroke-width:2px
    style CI fill:#bbf,stroke:#333,stroke-width:2px
    style TI fill:#bfb,stroke:#333,stroke-width:2px
    style OI fill:#ffd,stroke:#333,stroke-width:2px
```
"""

  with open("ontology_mermaid.md", "w") as f:
    f.write("# Golden Grid Ontology Structure\n\n")
    f.write(mermaid)

  print("Mermaid diagram saved to ontology_mermaid.md")
  print("You can paste this into any Markdown viewer that supports Mermaid!")


if __name__ == "__main__":
  print("Generating visualizations...\n")
  generate_simple_ascii_diagram()
  generate_pydantic_to_mermaid()
  generate_erdantic_diagram()

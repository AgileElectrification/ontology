# Golden Grid Ontology Structure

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

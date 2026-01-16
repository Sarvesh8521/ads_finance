


```mermaid
flowchart TD
    A[Start] --> B

    subgraph HorizontalSection
        direction LR
        X1 -- Next --> X2 -- Next --> X3
    end

    B --> X1
    X3 --> C[Continue TD flow]

```
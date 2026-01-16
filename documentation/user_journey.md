## 1. Create Estimate
```mermaid
flowchart LR
A[Click <br>'Estimates' <br>on Sidebar] --> B[Click 'Create Estimate' button]
B --> C[Fill Estimate Form]
```

## 2. Upload Purchase Order
```mermaid
flowchart LR
A[Click <br>'Estimates' <br>on Sidebar] --> B[Find Estimate by Number]
B --> C[Upload Purchase Order]
```

## 3. Create IO 
```mermaid
flowchart LR
    A[Click <br>'Estimates' <br>on Sidebar] --> B
    B[Find Estimate<br>by Number] --> C[Click 'Create IO'<br>Button]

    C --> D[Select Vendor<br>for Campaign]
    D --> E[Select Teamlead<br>for RO Generation]

    E --> F[Fill <i>Site Name, Ad Unit,<br>Buying Type, Media Cost</i>]

    F --> G[Submit Form]
    G --> H[IO is Generated<br>with IO Number]

```

## 4. Approve IO
```mermaid
flowchart LR
A[Click <br>'Team IO Approvals' <br>on Sidebar] --> B
B[Find Row For <br>IO <br>by Number]
B --> K[Click <br>'Check Approval' <br>Button]
K --> C[Check PO Document]
C --> D{Approve <br>or <br>Reject}
D -- Approve --> E[IO approved]
D -- Reject --> F[IO rejected]
```

## 5. RO generation
```mermaid
flowchart LR
A[Click <br>'Team RO Approvals' <br>on Sidebar] --> B
B[Find Row For <br>IO <br>by Number]
B --> C[Click <br>'Check Approval' <br>Button]
C --> D[Check PO Document]
D --> E{Approve or Reject}
E -- Reject --> F[Rejected by TL]
E -- Approve --> G
G --> H[Select Team Member <br>responsible for <br>Release Process]
H --> I[Fill <i>Site Name, Ad Unit,<br>Buying Type, Media Cost</i>]
I --> J[RO Approved TL]

```

## 6. RO Approval
```mermaid
flowchart LR
A[Click <br>'Finance RO Approvals' <br>on Sidebar] --> B
B[Find Row For <br>IO <br>by Number]
B --> C[Click <br>'Check Approval' <br>Button]

```


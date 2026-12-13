# Diagram recipes and layout formulas

Choose the relationship first. Keep stable, meaningful node IDs and
put readable words in the labels. Reuse a block as a starting point or
convert one directly from this file.

```bash
uv run scripts/mermaid_to_excalidraw.py references/design-patterns.md --block 1 -o decision.excalidraw --html
```

## 1. Decision with a recovery path

Input → action → question → labeled outcomes. Name what makes a retry
safe. Use TD for narrow pages, LR for a wide strip. Use RL or BT when
the reader should trace the dependency backwards.

```mermaid
flowchart TD
    draft([Draft]) --> validate[Validate fields]
    validate --> valid{Valid?}
    valid -->|Yes| save[Save change]
    valid -->|No| explain[Show field errors]
    explain --> correct[Correct fields]
    correct -.->|Resubmit| validate
    save --> receipt([Show receipt])
```

## 2. Fan-out and join

One source → independent operations → explicit join → result. State
whether the join requires every result. Keep distinct conditions on
parallel edges. A tree omits the join.

```mermaid
flowchart LR
    change[Change] --> unit[Unit checks]
    change --> contract[Contract checks]
    unit --> gate{Both pass?}
    contract --> gate
    gate -->|Yes| land[Merge]
    gate -->|No| fix[Return for revision]
```

## 3. Architecture boundary

Caller → named interface → effects. Name the boundary in a subgraph.
Keep storage and background work distinct. Show the return path only
when it tells the reader something new.

```mermaid
flowchart LR
    user([Client]) -->|POST /exports| api
    subgraph service[Export service]
      api[API] --> jobs[Job queue]
      jobs --> worker[Worker]
    end
    worker --> store[Object store]
```

## 4. Sequence with a result

One participant per lifeline. Put calls and replies in time order.
Use actual message names when documenting a real system.

```mermaid
sequenceDiagram
    Client->>API: POST /exports
    API->>Queue: Enqueue job
    Queue-->>API: Job ID
    API-->>Client: 202 Accepted
```

## 5. State and retry

Use states for stable conditions and label the event that changes each
one. A failed attempt and a permanently failed job are different states.

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Running: claim
    Running --> Queued: retry
    Running --> Ready: published
    Ready --> [*]
```

## Sizing

For flow layouts the importer measures nodes in 18 px Cascadia and edge
labels in 16 px Cascadia. Let `w` be the widest line, `h` the line count × font size ×
1.25. With `k` equal to 1 for a rectangle, √2 for an ellipse and 2 for a
diamond, the minimum dimensions in pixels are

```text
width  = ceil(max(w + 50, w / 0.75, (w + 16) × k))
height = ceil(max(h + 30, h / 0.65, (h + 12) × k))
```

For each axis take the largest ratio of minimum to original size across
the diagram, with a floor of 1. Apply that factor to coordinates, shapes
and arrow bends together. A self-loop spans the middle half of a node's
side and extends beyond its outline by at least 52 pixels. These are
implemented in [scene.js](../../viz/assets/web/scene.js).

For custom composition, center the label at the node center. For a row
of `n` boxes, use `rowWidth = sum(widths) + (n − 1) × gap`. Start at
`centerX − rowWidth / 2` and advance by each box width plus the gap. Allow
space for the longest edge label and both arrowheads. For the next row,
advance by the tallest box plus the routing space. Inspect actual crossings,
especially in feedback paths. Split a dense result before shrinking text.

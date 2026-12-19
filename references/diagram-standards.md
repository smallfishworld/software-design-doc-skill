# Diagrams for a software design

[Logical architecture](#logical-architecture) · [Flowchart](#flowchart) · [Other views](#other-views) · [Visual checks](#inspect-the-rendered-figure)

Choose the tool [per figure](diagram-guide.md#choose-per-figure). Follow required project notation. Otherwise choose the smallest view that answers the reader's question. Use the document caption to name the subject, scope and viewpoint. Omit a duplicate title inside the image. Give standalone exports their own context.

| Reader's question | View | What belongs on an arrow |
| --- | --- | --- |
| Who interacts across the system boundary? | Context | Purpose of the interaction |
| Which component depends on which? | Logical architecture | Capability used, from consumer to provider |
| What happens for a given input? | Flowchart | Outcome at a decision, simple succession elsewhere |
| Who initiates each exchange, and when? | Sequence | Message, result or event |
| What changes a persistent state? | State | Event, guard and effect |
| Where does the data move? | Data flow | Named payload, from producer to consumer |

Use the same names as the document. Use the reference document’s palette, notation, sizing and captions when supplied. For print on a light background, the examples emphasize the shared owner in navy and decisions in amber. Match the target theme and check contrast, or omit custom styles for viewers that switch themes. Keep current and proposed views separate where possible. Mark proposed elements in a comparison with text and a key. Verify existing edges against active code or configuration. Keep assumptions and missing decisions visible outside the figure.

## Budget the page before drawing

For a first portrait draft, aim for 4–8 major components or 6–10 flow nodes. Treat these as layout cues. Keep each label to one line where possible (roughly 4–8 Chinese characters per action). Move owners repeated at every step, lists of methods and policy details into prose. Preserve identifiers and decision conditions. If the source is all you can deliver, still do this pass.

When two callers both use two providers, a full mesh often puts labels over crossing lines. Group peers by adjacency, shorten edge labels, or scope the view to the control path and describe the separate data path beside it. State what is omitted. Never invent an intermediary or change edge direction for layout.

## Logical architecture

1. List the major responsibilities across the whole system in scope. Pick one level of detail. For each important edge, read “A calls B to …” or “A depends on B for …” aloud. Do not reverse an arrow just because B returns data.
2. Group by real boundaries. Keep external dependencies outside the system. If layered, arrange layers in bands and check their order after rendering. For peers or event-driven designs, show the actual topology. Avoid turning a workflow into a row of boxes.
3. Label nodes with short nouns and edges with specific verbs or contracts. Put long responsibilities, technology details and interface parameters in adjacent prose or tables. Use a single relationship convention per view. Separate control from payload flow if they point in opposite directions.
4. Keep the overview readable. Replace a dense cluster with its named subsystem and expand it in a separate view. Preserve important shared services and cross-boundary dependencies.

**Example · Proposed configuration subsystem.** Arrows point from callers to providers. The editing and query interfaces share one configuration service. Only that service can change the stored version.

```mermaid
flowchart TB
    subgraph system["配置子系统"]
        edit["编辑接口"] -->|提交变更| config["配置服务"]
        query["查询接口"] -->|读取当前版本| config
        config -->|检查格式| check["格式校验器"]
    end
    config -->|保存版本| store[("外部存储")]
    classDef primary fill:#174A73,color:#FFFFFF,stroke:#103750
    classDef peer fill:#EFF6FD,color:#173552,stroke:#6285A3
    class config primary
    class edit,query,check,store peer
    style system fill:#F8FAFC,stroke:#94A3B8,color:#173552
```

The two interfaces are peers. Their position implies neither execution order nor separate processes. Explain an architectural consequence in the document, for example “配置服务负责写入新版本，两个接口都不需要持有存储凭据。”

<details>
<summary>PlantUML alternative · the same dependencies as packaged components</summary>

Use this view when the component boundary matters. For a quick dependency review, the Mermaid map above already shows all four calls. [Editable source](../examples/diagrams/components.puml)

![Configuration components and external store](../examples/diagrams/components.svg)

</details>

## Flowchart

1. Bound the scenario with a trigger and the outcomes the caller can observe. Start with the successful path, usually top to bottom. Add only branches that change an outcome, owner or recovery action.
2. Use short verb phrases for steps and questions for decisions. Label **every** decision exit with a distinct condition. Use yes/no only for a clear binary question. Leave straightforward succession unlabeled. Join branches only when the remaining behavior is identical. Use explicit fork/join notation for parallel work.
3. End a rejection near its decision. Route a retry back to the exact repeated action, showing its stop condition and exhausted outcome. If the policy is unknown, label the open decision in prose. Avoid an invented retry loop.
4. Combine adjacent steps with the same owner when there is no intervening choice. End at the agreed outcome. Leave later queries and speculative failure policies in prose unless they change this scenario.
5. Walk the graph from the trigger for each outcome. Look for an unreachable result, a failure path that reports success, or a cycle without a specified exit. For a long-running service, identify the wait state or next event.

**Example · Proposed handling of one configuration change.** Assume a failed save leaves the active version intact. A format error must never reach storage.

```mermaid
flowchart TB
    start(["收到变更"]) --> valid{"格式正确？"}
    valid -->|否| reject(["返回格式错误"])
    valid -->|是| write["保存新版本"]
    write --> saved{"保存成功？"}
    saved -->|否| keep(["保留旧版并报错"])
    saved -->|是| done(["启用新版并返回成功"])
    classDef step fill:#EFF6FD,color:#173552,stroke:#6285A3
    classDef decision fill:#FFF6E0,color:#633F0B,stroke:#B08B4F
    class start,write,reject,keep,done step
    class valid,saved decision
```

<details>
<summary>PlantUML alternative · the same decisions with responsibility lanes</summary>

Use lanes to review who checks the format, persists the version and reports the result. The caller sees the same three outcomes as above. [Editable source](../examples/diagrams/activity.puml)

![Configuration change across three owners](../examples/diagrams/activity.svg)

</details>

Keep examples illustrative. Do not carry these components, policies or branches into an unrelated project.

## Other views

- **Context** — center the system among external roles and systems. Omit internal components.
- **Sequence** — order participants from initiator to downstream services. Distinguish calls, asynchronous events and meaningful returns. Use alternatives or loops for significant rejection, timeout, retry and recovery behavior.
- **State** — name stable conditions and mark the initial state. Check reachability, competing guards, cancellation and recovery. Mark terminal states only where the lifecycle ends.
- **Data flow** — distinguish sources, transformations, queues, stores and sinks. Identify transfers of ownership and significant backpressure, overflow or cleanup behavior.
- **Runtime and deployment** — distinguish devices, execution contexts and artifacts. Show relevant placement, channels, protocols, synchronization, blocking and resource ownership. Use actual runtime units for embedded systems. Omit speculative priorities, queue sizes and budgets.
- **Formal UML** — use component interfaces and client-to-supplier dependencies, or architecturally significant types with correct multiplicity and ownership. Reserve formal names for diagrams that follow their notation. See [UML](https://www.omg.org/spec/UML/2.5.1/PDF) and [C4 notation](https://c4model.com/diagrams/notation).

## Inspect the rendered figure

- Read the diagram at its actual placement width. For A4 portrait, start around 15–16 cm wide and aim for labels of at least 9 pt after scaling. Check Chinese glyphs, arrowheads, captions, cropping and margins. For a tall flow, fit the height as well as the width. If it still spills onto another page or becomes too small, split at a meaningful handoff.
- If labels collide, shorten them or move details to the caption. If edges cross, reorder peers, move shared providers toward their callers, or split the view. If a row is too wide, switch to top-down layout. Render and inspect again after each change.
- Use consistent shapes, fonts and restrained color. Explain nonstandard symbols, groupings and line styles. Check that the meaning survives grayscale printing.
- Match the figure to the text and interface tables. Verify direction, ownership and fault paths. Confirm the source, rendered image and document reference are current.
- If visual inspection is unavailable, check source structure and labels, SVG dimensions, viewBox and font sizes, or PNG bounds and whitespace. Report which checks ran and that visual review remains pending.

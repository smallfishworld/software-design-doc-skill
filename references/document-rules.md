# Evidence, editing and review

## Evidence and conflicts

Keep a working note for each consequential claim with its source, location, version and impact. Use these tags internally if useful.

| Class | What supports it |
| --- | --- |
| REQ | Approved requirement ID, section or confirmed user decision |
| CODE | Active build target, path, symbol or configuration at the selected revision |
| DOC | Existing document, version, section, page or figure |
| DESIGN | Proposed choice, reason and tradeoff |
| ASSUMPTION | Premise to verify and what would change if false |
| TODO | Open decision and the consequence of leaving it unresolved |

Use requirements for intended behavior and code for observed behavior. An older design can explain intent. If sources conflict, record both locators and the consequence. Distinguish “not found in the inspected paths” from a confirmed absence. Never fill gaps with plausible numbers or implementation facts.

Map each major user capability to an owner and each important constraint to a design response. For mixed inputs, compare these with observed behavior. Publish a trace table only when it aids review or is required. Always surface uncovered requirements and consequential assumptions.

Keep reusable rules, examples and templates independent of any one project. In the actual document, use the project's names consistently. Preserve identifiers exactly. Expand unfamiliar abbreviations once with the full name and local meaning where useful.

## Editing pass

Read the section without its heading. Can the reviewer tell what happens, who decides or why a constraint matters? Fix the weakest sentence first. Do not force every paragraph into the same pattern.

The right column assumes the facts in the middle column are available.

| Draft | Known facts | Revision |
| --- | --- | --- |
| 本模块主要负责对任务进行统一管理。 | 任务服务登记任务，执行器负责运行。 | 任务服务登记任务，执行器领取后开始运行。 |
| 通过引入缓存机制，有效提升了系统性能。 | 方案拟缓存最近一次结果，刷新前可能读到旧值。 | 建议缓存最近一次结果。命中缓存时无需查询数据源，但刷新前可能读到旧值。 |
| 系统具备完善的异常恢复能力。 | 仅规定断线后提示用户，未规定自动重连。 | 连接断开后，客户端提示用户。是否自动重连仍待确认。 |
| 如下图所示，系统整体架构主要由以下几个模块组成。 | 图中已有完整的模块名称。 | 删掉这句。若模块边界有争议，直接解释划分理由。 |

- Keep facts when tightening prose. “最多重试两次” and “共尝试两次” have different meanings. Preserve qualifiers such as “仅在离线时”, “可” and “必须”.
- Replace empty assurances with supported behavior. If evidence is missing, cut the assurance or state the precise question. Avoid inventing a mechanism merely to make a sentence concrete.
- For “基本设计概念”, explain the system's structure and dependency direction in ordinary paragraphs, then zoom into the relevant modules. Put source locators in references or findings unless a path or symbol changes the decision.
- Remove boilerplate introductions, repeated summaries and lists copied from template prompts. Use a table for a real comparison or lookup. Keep rationale near the choice, without retelling every cell.

## Review only

Report supported findings in descending impact. For each, identify the location, evidence, failure condition, consequence and concrete correction. Prioritize broken contracts or loss over local ambiguity. Separate questions and optional improvements from defects. If no significant issue is supported, say so. State the inspected revision, coverage gaps and any checks that could not run.

## Incremental updates

Baseline the accepted document, including version, modification time if available, affected chapters, tables, figures and outstanding issues. Record the requested scope. Track approved, user-edited and pending material across revisions. Update dependent references and the revision record when applicable. Never invent dates, reviewers or approvals.

Preserve mandatory chapter names, order and styles. Place missing content in the closest suitable section. For a user-edited Word original, edit a copy and sync any required Markdown mirror from the accepted Word result. Finish with a whole-document consistency check and report substantive changes, remaining decisions and limits.

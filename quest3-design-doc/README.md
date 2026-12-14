# Design Doc: Fixed Workflows vs AI Agents

## Summary
A **fixed workflow** is a pipeline where code decides the steps and the LLM fills in one or two of them. An **agent** is a loop where the LLM decides which step or tool comes next. Workflows are cheaper, faster, testable and auditable. Agents handle open-ended tasks but cost more, vary run to run, and need guardrails.

**Rule of thumb:** if you can write the steps down in advance, build a workflow. Use an agent only when the path depends on what the model finds along the way.

## Comparison
| | Fixed workflow | Agent |
|---|---|---|
| Who picks the next step | Code | LLM |
| Predictability | High | Variable |
| Cost / latency | Low, constant | Higher, unbounded without limits |
| Testing / audit | Easy | Hard (non-deterministic paths) |
| Best for | Repeatable, well-defined tasks | Open-ended, multi-step problems |

## Example 1: Daily news digest (brand social media)
- **Task:** Summarise industry news each morning and suggest post ideas.
- **Steps are known:** fetch feeds, summarise, format, publish.
- **Recommendation: Fixed workflow.** The LLM is used once, to summarise. Same steps every day, low cost, easy to schedule. An agent would add cost and randomness for no gain. (This is exactly Quest 2.)

## Example 2: Invoice processing (finance team)
- **Task:** Extract fields from invoices, validate against purchase orders, post to accounting.
- **Steps are known and must be auditable.**
- **Recommendation: Fixed workflow.** Use the LLM only for extraction, then deterministic validation rules and a human approval step for mismatches. Auditors need the same path every time, and a free-running agent could skip or reorder checks.

## Example 3: Customer support for a SaaS product
- **Task:** Resolve varied tickets: billing errors, bugs, account access, how-to questions.
- **Steps are unknown up front.** One ticket needs a refund lookup, another needs log inspection and a docs search.
- **Recommendation: Agent**, with limits: a restricted tool set (order lookup, docs search, ticket update), a step cap, no money-moving actions without human approval, and escalation to a person when confidence is low. Optionally put a fixed workflow in front (classify first, then route only complex tickets to the agent).

## Decision checklist
1. Can I list the steps in advance? **Yes: workflow.**
2. Does the right next step depend on intermediate results? **Yes: consider an agent.**
3. Is the action costly, regulated or irreversible? **Add fixed checks and human approval either way.**
4. Start with a workflow. Move to an agent only when the workflow can't cover the cases.

# SupportPilot - referral demo and preparation

## A truthful introduction

"This is an AI-assisted local support investigation prototype. I used coding assistance to build it and am studying and extending the implementation. It combines scoped records, policy retrieval and local model classification with server-enforced approval gates. All data and actions are simulated."

Do not describe this as deployed at Deriv, used by customers, production-ready, autonomous end to end or a proven hallucination-free system.

## Five-minute demonstration

1. Sign in as **Support lead**. Explain that the queue contains only cases from that user's team.
2. Open CS-1042. On a fresh database it shows a failed notification, pending request and no receipt. Run an investigation with the model enabled.
3. Open **Read-only tool trace**. Explain that the server calls the contracts; the model does not choose or execute tools. Open **Model result / validation** and inspect record and policy quotes.
4. Explain the distinction between the optional model classification and the deterministic rule/policy report. If the model fails, show the labelled fallback rather than hiding it.
5. Enter a reason, acknowledge the evidence, and approve the simulated notification retry. Show the receipt and unchanged request/payment status. Reload to show persistence.
6. Open CS-1043 and disable the model. Investigate and escalate. Show that identity remains pending; support cannot approve identity documents.
7. Sign out, choose **Reviewer**, and show that investigation is disabled. Choose the compliance account to show its separate case queue.

The working folder's database retains completed demo actions. For a fresh demo, stop the server and set `SUPPORTPILOT_DB` to a new local file before starting. Do not remove a database containing anything you need to retain.

## Questions you must be able to answer

**Why use an LLM if rules already classify these cases?**
This intentionally small demo has deterministic ground truth for known states. The LLM demonstrates evidence selection/classification under a strict contract, not a necessary improvement over rules. A production extension would need harder unstructured cases and evaluation showing the model adds value. Do not claim this demo establishes that value.

**How is this different from a document chatbot?**
It joins case-specific operational facts with runbooks, stores an evidence snapshot, proposes one bounded action, and verifies a staff-approved state change with an audit record.

**What happens if the model says to retry an already delivered notification?**
The record classifier prioritises an existing receipt. A conflicting model finding is rejected. The action endpoint independently reclassifies current state and does not trust the model's proposal.

**Why not let the LLM generate the final reply?**
The current draft is a deterministic template bound to records. This reduces the surface for unsupported promises. A free-form draft could be an evaluated future feature with human review; it is not implemented here.

**What can quotation checks prove?**
Only that the quoted string occurs in an allowed source. They do not prove entailment, completeness or accuracy of all reasoning.

**Why both a hash and an expiry?**
The hash catches changed case records; expiry prevents indefinitely reusing old snapshots even if records appear unchanged. Neither replaces rechecking external state for real integrations.

**What is idempotency?**
An exact repeated approval request returns the same stored receipt. Reusing its key for another actor, case, run or reason fails. A database uniqueness constraint also prevents a second action for the same investigation.

**Does this guarantee exactly-once external delivery?**
No. The simulator's changes and receipt are in one local transaction. A remote provider would require provider-side idempotency and reconciliation after uncertain outcomes.

**What needs work before production?**
Real identity provider and MFA, HTTPS, rate limits, migrations, retention controls, independent evaluation, observability, provider reconciliation, realistic integration testing and user feedback.

## Your next hands-on contribution

Before presenting, implement one change yourself with guidance: add a second failed-notification error type and a new runbook, extend the policy gate, add a scenario, run the checks, and explain why that action is or is not safe. Record what you changed in Git. This is stronger evidence of understanding than memorising a demo.

## Potential CV wording after review

SupportPilot | AI-assisted customer support operations prototype

- Built a local support workspace combining team-scoped case records, BM25 runbook retrieval and Ollama classification with independently validated evidence citations.
- Implemented supervisor approval, expiring evidence snapshots, duplicate-safe simulated actions and an audit trail; separated model output from server-side execution authority.

Keep the prototype/AI-assistance labels and do not add deployment or customer-impact claims without evidence.

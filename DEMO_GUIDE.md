# SupportPilot usage guide

Start the app using the [README](README.md) and sign in as **Support lead**. The demo contains fictional cases and simulates all actions.

## Investigate a failed notification

1. Open **CS-1042**. A fresh workspace shows a failed notification and no receipt.
2. Run an investigation and expand **Read-only tool trace** to inspect the records and runbook excerpts.
3. Open **Model result / validation** to see whether the optional model classification was accepted. Invalid output produces a labelled rule-based result.
4. Enter a reason, acknowledge the evidence, and approve the simulated retry. The receipt shows a new attempt. The request and payment status stay unchanged.

## Review a separate case

Open **CS-1043**, disable the model and run an investigation. After supervisor approval, the case moves to the review queue. The identity status stays pending. The reviewer account can inspect cases but cannot approve actions, and the compliance account has a separate queue.

Point `SUPPORTPILOT_DB` at a new local file before launch to start with fresh synthetic data. Previously recorded actions are preserved in the original database.

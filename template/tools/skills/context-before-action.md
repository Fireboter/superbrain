---
name: context-before-action
description: Always fetch live library documentation via Context7 before writing code with any external library, framework, API, or CLI tool. Prevents hallucinated APIs and deprecated method bugs.
---

## The Rule

Before writing code that uses any external library, framework, API, or CLI:

1. Call `context7 resolve-library-id('[library name]')`
2. If found: fetch the relevant docs section
3. Then write the code

**Skip with:** add "no-context7" anywhere in your message.

## Why This Exists

Training data has a cutoff. Libraries change. Deprecated methods, renamed options, and changed defaults cause silent bugs that are hard to trace. Context7 takes 2 seconds and prevents hours of debugging.

## Examples That Trigger This

```
"write React component with hooks"        → fetch React docs
"use Stripe Checkout API"                 → fetch Stripe docs
"run docker compose up"                   → fetch Docker Compose reference
"call OpenAI chat completions"            → fetch OpenAI API docs
"npm run build with vite"                 → fetch Vite docs
"use SQLAlchemy ORM"                      → fetch SQLAlchemy docs
"configure pytest with pytest.ini"        → fetch pytest docs
```

## Examples That Do NOT Trigger This

```
"rename this variable"                    → no external library involved
"add a comment to this function"          → no external library involved
"explain what this code does"             → reading, not writing
"fix this typo"                           → no external library involved
```

## The Process

```
You: "Add Stripe webhook handling to the payments route"

Brain:
  1. context7 resolve-library-id("stripe")
     → found: /stripe/stripe-python, docs available
  2. context7 get-library-docs("/stripe/stripe-python", topic="webhooks")
     → fetches current webhook verification docs
  3. Write the code using the actual current API
  4. No hallucinated method names, no deprecated patterns
```

## Skipping

Valid reasons to skip: "no-context7" in message, or it's a library you know has no Context7 entry (check first), or pure logic/utility code with no external deps.

When skipping: explicitly note in your response that you're working from training data for this library.

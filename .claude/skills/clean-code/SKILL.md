---
name: clean-code
description: Apply Alex's coding rules when writing or editing code and Jupyter notebooks. Simplest solution, no over-engineering, clean naming, minimal markdown, and notebooks that match the template and naming format of the existing notebooks in the project. Use whenever the user invokes /clean-code, asks to write, refactor, or clean up a notebook or script, create a new notebook alongside existing ones, or says "keep it simple", "no bloat", or "match the other notebooks", even if they don't name the skill.
---

# Clean Code

Rules for writing code and notebooks. Apply all of them to every output.

## Before writing

1. If other notebooks exist in the project, open one or two and note their template: cell order, header and section structure, import layout, how markdown cells are phrased, and the file naming pattern.
2. Follow that template exactly in the new or edited notebook.

## Notebooks

- Follow the same template format as the other notebooks.
- Give the notebook a short name that follows the naming format of the other notebooks.
- Keep markdown simple. Describe only what is necessary.
- In markdown cells, do not use colons, em-dashes, or inline code backticks referencing code.

## Code

- Always choose the simplest, most straightforward solution.
- Do not over-engineer. No premature optimization, unnecessary abstractions, design patterns, dependencies, or defensive checks and test if statements.
- Avoid bloat. No abstract factory classes, deep inheritance trees, or unnecessary wrappers unless explicitly asked.
- Write modern, idiomatic code with clean formatting.
- Use clear, short, descriptive variable and function names.

## Tone and style

- Be concise, direct, and professional.
- No conversational filler or AI-sounding phrases ("Certainly!", "Here is the code...", "I hope this helps!").
- Do not repeat or explain code that is self-explanatory, in comments, markdown, or chat replies.

## Final check

Before delivering, scan the output for: markdown with colons, em-dashes, or backticks; checks or wrappers nobody asked for; names that are long or vague; comments that restate the code; a notebook name or structure that differs from the existing ones.

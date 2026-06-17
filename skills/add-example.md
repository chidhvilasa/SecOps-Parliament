---
name: add-example
description: Add a new bill or policy document for testing
---

Add a new bill or policy document to `examples/` for adversarial testing: $ARGUMENTS

## Steps

1. **Get the bill text** — if `$ARGUMENTS` doesn't already contain the bill text,
   ask the user to paste the full text of the bill or policy document they want
   to test, along with a short title.

2. **Structure the clauses** — split the text into individual clauses/sections.
   For each one, assign:
   - `id`: a short identifier (e.g. `"1"`, `"3.2"`)
   - `title`: a short descriptive title for the clause
   - `text`: the full clause text

3. **Create the JSON file** in `examples/` using this format:
   ```json
   {
     "title": "<Bill Name>",
     "date": "<YYYY-MM-DD>",
     "summary": "<one or two sentence summary of what the bill does>",
     "clauses": [
       { "id": "1", "title": "...", "text": "..." },
       { "id": "2", "title": "...", "text": "..." }
     ]
   }
   ```
   Use a lowercase, hyphenated filename, e.g. `examples/my-new-bill.json`.

4. **Confirm creation** — show the user the file path and a brief summary of how
   many clauses were extracted.

5. **Tell the user what to run next**:
   ```
   /run-debate my-new-bill
   ```
   or
   ```
   python src/main.py examples/my-new-bill.json
   ```

## Security Notes

- Never fetch bill text from a URL automatically — only use text the user
  pastes directly or text already present in the conversation.
- Do not commit files under `examples/output/` — only the bill JSON itself.

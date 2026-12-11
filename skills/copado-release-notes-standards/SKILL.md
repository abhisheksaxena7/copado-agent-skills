---
name: copado-release-notes-standards
description: "Standards and template for writing release notes. Load whenever the user asks to create, draft, write, or rewrite release notes. Ensures every note answers what changed, when, why it matters, what each persona must do, and where to get help, using the H2 and H3 structure from the standard."
license: MIT
compatibility: "No external tools. Cite only versions, dates, and names the user supplied or that were verified. Ask when one of those is missing."
metadata:
  author: "Austin Rose"
  version: "0.1.0"
  domain: "copado-documentation"
---

# Release Notes Standards

Follow this template every time you write release notes.

## Five questions every release note must answer

1. **What's changed?**
2. **When did it change?**
3. **What's important or valuable about this change?**
4. **What do I need to do, based on each persona?**
5. **How do I learn more or get help?**

## Structure

- Use an **H2** for the headline of each feature or change. State the outcome plainly, for example "Dark mode is now generally available".
- Use **H3** sections beneath it, one per topic:
  1. **Availability and timing.** What version or release delivers it, when it shipped, and what to do if the user does not receive updates automatically (what changed, when).
  2. **Value.** Why it matters. Lead with the benefit and use a short bullet list of key capabilities.
  3. **How to use or activate it.** Concrete steps, including the exact menu or tab names. Call out any action required per persona (for example admin, developer, end user).
  4. **Learn more or get help.** Link to documentation or a resource center, and mention any Q&A session or support channel.
- Write in a friendly, direct tone. Address the reader as "you".
- Keep each section short. Start with what the reader gains, then what they must do.

## Template

```markdown
## <Feature> is now <available / improved>

<One short paragraph: what changed, who asked for it or why it was built, and its status.>

### <Upgrade or availability heading, with version>
<Release or version, when it shipped, and how to get it if updates are not automatic.>

### <Heading about the benefits>
<Intro sentence.>
- <Benefit or capability>
- <Benefit or capability>

### <Activate or use it in seconds>
<Steps with exact menu and tab names. Note actions needed per persona.>

### <Visit the resource center for more details>
<Link to docs, support, or upcoming Q&A.>
```

## Before finishing

1. Confirm all five questions are answered.
2. Confirm the timing and version are stated, not implied.
3. Confirm each affected persona knows what to do, or is told no action is needed.
4. Confirm a help or documentation pointer is included.
5. Only cite versions, dates, and names you were given or verified. Do not invent them. Ask the user if missing.

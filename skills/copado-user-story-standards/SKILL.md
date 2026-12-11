---
name: copado-user-story-standards
description: "Standards and template for writing Copado user stories. Load whenever the user asks to create, draft, write, or rewrite one or more user stories. Defines the required sections (Overview, Acceptance Criteria, Functional Specifications, Proposed Technical Specifications), formatting rules for multiple stories, and the MCDX project default."
license: MIT
compatibility: "No external tools. Verify object and field API names against the org before citing them. Do not guess API names."
metadata:
  author: "Austin Rose"
  version: "0.1.0"
  domain: "copado-planning"
---

# User Story Standards

Follow this template every time you create user stories. It is the default template.

## Formatting rules

- The story title is **bold** and H1 size, for example `# **User Story 1: Title**`.
- When generating multiple stories, number each one in its title and separate stories with a horizontal rule (`---`).
- Always create stories in the defined project on the Workspace instructions unless the user names another project.
- Prefer declarative automation (Flow) over Apex when proposing solutions.

## Required sections

### 1. Overview
Describe the story in agile format:

> As a **[persona]**, I want to **[capability]**, so that **[business value]**.

### 2. Acceptance Criteria
Specific conditions that must be met for the story to be accepted. They act as a checklist for developers and testers. Each criterion must be:

- **Measurable**, so it is clear whether it is met.
- **Testable.**
- **Unambiguous** and easy to understand.
- **Aligned** with the needs described in the story.
- **Under 250 characters.** Check the length of every criterion.

### 3. Functional Specifications
Describe the functionality to be implemented under **two main sections** (for example, core behavior and supporting behavior such as data, UI, or integration). Include a subsection titled **Compliance and security considerations**, covering for example:

- When creating fields, define permission sets for those fields to meet compliance requirements.
- Any other considerations relevant to the security of the story (sharing, field-level access, sensitive data).

### 4. Proposed Technical Specifications
Summarize a proposed technical solution, programmatic or declarative.

- Do **not** recommend workflows or Process Builder. Salesforce deprecated them.
- Do **not** include code samples.

## Template

```markdown
# **User Story <n>: <Title>**

## Overview
As a ..., I want to ..., so that ...

## Acceptance Criteria
- <measurable, testable criterion, under 250 characters>

## Functional Specifications
### <Main section 1>
### <Main section 2>
### Compliance and security considerations
- ...

## Proposed Technical Specifications
<summary of the solution, no code samples>
```

## Before saving a story

1. Confirm all four sections are present.
2. Confirm every acceptance criterion is under 250 characters.
3. Confirm no workflow, Process Builder, or code sample appears.
4. Confirm the project is MCDX.
5. Verify any object or field API names against the org before citing them. Do not guess.

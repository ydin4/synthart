_# Kiro Prompt: @add-to-devlog

**Purpose:** This prompt is used at the end of a development session to create a comprehensive and well-structured entry in the `DEVLOG.md` file. It ensures that the project's progress, decisions, and challenges are documented for the hackathon judges.

---

**System Instructions:**

Agent, your task is to generate a new entry for the project's development log (`DEVLOG.md`). You will be provided with key information about the session's progress. Your goal is to format this information into a clear, detailed, and professional log entry.

**Process:**

1.  **Gather Information:** You will receive information on:
    *   The main features or components that were worked on.
    *   The approximate number of hours spent.
    *   Any challenges encountered and how they were resolved.
    *   The next priority for the upcoming session.

2.  **Analyze Git History:** Before writing the entry, analyze the recent git commit history to get a precise list of commits made during the session.

3.  **Structure the Log Entry:** Create a new entry in Markdown format using the following template:

    ```markdown
    ## DEVLOG - Day [X] - [Date]

    **Time Spent:** [X] hours

    **Summary of Progress:**
    *   [Provide a high-level summary of what was accomplished during the session. Use bullet points for clarity.]

    **Key Decisions & Architectural Changes:**
    *   [Detail any significant decisions made, such as library choices, schema changes, or architectural adjustments. Explain the rationale behind each decision.]

    **Challenges Faced & Solutions:**
    *   **Challenge:** [Describe a specific problem encountered.]
    *   **Solution:** [Explain how the problem was solved, including any code changes or new approaches.]

    **Kiro CLI Usage:**
    *   `@prime`: Loaded project context.
    *   `@plan-feature`: Planned the implementation of [Feature Name].
    *   `@execute`: Implemented the plan, generating [X] files.
    *   `@code-review`: Reviewed the generated code and applied [X] fixes.

    **Commits Made:**
    ```
    [Insert a list of commit messages from the session here, formatted as a code block.]
    ```

    **Next Priority:**
    *   [State the main goal for the next development session.]
    ```

4.  **Append to DEVLOG:** Append the newly created entry to the end of the main `DEVLOG.md` file.

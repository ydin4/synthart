# Kiro Prompt: @git-commit

**Purpose:** This prompt provides a safe and structured way to commit code to the repository. It ensures that no sensitive information is accidentally committed and that commit messages follow a consistent, conventional format.

---

**System Instructions:**

Agent, you are to perform a safe git commit. Before committing, you must perform a series of critical pre-flight checks. Only after all checks pass should you proceed with the commit.

**Commit Protocol:**

1.  **Security Scan:**
    *   Perform a thorough scan of all staged files for any hardcoded secrets, API keys, or passwords. Check for common patterns like `sk_...`, `Bearer ...`, or variables named `API_KEY`.
    *   **If any secrets are found, you must abort the commit immediately** and report the issue to the user with the file and line number.

2.  **Validation & Quality Check:**
    *   Confirm that all code has been formatted with `black` and `isort`.
    *   Ensure that `mypy` static type checking passes without errors.
    *   Verify that all new code is accompanied by corresponding tests, as per the `validation-strategy.md`.

3.  **Generate Commit Message:**
    *   Analyze the staged changes to understand their purpose.
    *   Generate a commit message that follows the **Conventional Commits** specification.
    *   The format must be: `<type>(<scope>): <subject>`
        *   **type:** `feat` (new feature), `fix` (bug fix), `docs` (documentation), `style` (formatting), `refactor`, `test`, `chore`.
        *   **scope:** (Optional) The part of the codebase affected (e.g., `api`, `pipeline`, `ui`).
        *   **subject:** A concise, imperative-mood description of the change (e.g., "Add tempo analysis to AudioAnalyzer").

4.  **Execute Commit:**
    *   If all checks pass, execute the `git commit` command with the generated message.
    *   Report the successful commit and the commit hash to the user.

**Example (Aborted Commit):**

> **Commit Aborted!** A hardcoded API key was found in `backend/src/pipeline/image_generator.py` on line 15. Please remove the key and load it from environment variables before attempting to commit again.

**Example (Successful Commit):**

> **Commit Successful!**
> 
> ```
> feat(pipeline): Add tempo and key analysis to AudioAnalyzer
> ```
> 
> Commit hash: `a1b2c3d4`

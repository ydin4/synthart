_# Validation & Testing Strategy: Music→Art Cover Generator

**Document Purpose:** This document defines the testing strategy, tools, and quality standards for the project. It ensures that the application is reliable, correct, and maintainable. Kiro CLI agents must write tests that conform to these guidelines and use the specified tools.

---

## 1. Testing Philosophy

Our testing strategy prioritizes confidence and correctness in the core processing pipeline. We will focus on unit tests for individual components and integration tests for small, self-contained audio samples. Given the MVP scope (no UI interaction logic beyond triggering a request), end-to-end UI testing is a lower priority than robust backend validation.

---

## 2. Testing Tools

| Tool | Category | Rationale |
| :--- | :--- | :--- |
| `pytest` | Test Runner | The standard, powerful, and flexible testing framework for Python. |
| `pre-commit` | CI/Hooks | Automates linting, formatting, and type-checking before commits, ensuring code quality is maintained automatically. |
| `black` | Formatter | Enforces a consistent and deterministic code style. |
| `isort` | Formatter | Automatically sorts and organizes imports. |
| `mypy` | Type Checker | Statically analyzes type hints to catch type-related errors early. |

---

## 3. Types of Tests

### Unit Tests

-   **Scope:** Individual functions or methods within a single module (e.g., a function in `synesthesia_mapper.py`).
-   **Goal:** Verify that each component behaves correctly in isolation.
-   **Location:** `/tests/unit/`
-   **Examples:**
    -   Test the color mapping function: given a specific `CreativeIntent` object, does it produce the expected hex color?
    -   Test a utility function for normalizing audio data.
    -   Test the Pydantic schemas to ensure they validate correct data and reject incorrect data.

### Integration Tests

-   **Scope:** Interactions between two or more pipeline components.
-   **Goal:** Verify that modules work together as expected.
-   **Location:** `/tests/integration/`
-   **Examples:**
    -   Test the full analysis pipeline: provide a short, known audio file and assert that the generated `CreativeIntent` object contains the expected values (e.g., correct tempo, key, mood).
    -   Test the `PromptBuilder` with a mock `CreativeIntent` to ensure it generates a well-structured and coherent prompt.
    -   Test the API endpoint (`/generate`) with a small, local audio file, mocking the OpenAI API calls. Verify that the endpoint returns a `200 OK` status and the expected JSON response structure.

### Golden Tests (Snapshot Tests)

-   **Scope:** Validating the output of complex, deterministic processes like prompt generation.
-   **Goal:** Ensure that the output of a function does not change unexpectedly over time.
-   **Implementation:** Store a "golden" version of the expected output (e.g., a final prompt text) in a file. The test runs the function and compares its output to the golden file. If they differ, the test fails, requiring the developer to either fix the regression or intentionally update the golden file.
-   **Location:** `/tests/golden/`

---

## 4. Test Coverage & Quality

-   **Target Coverage:** While we won't strictly enforce a percentage, all critical logic within the processing pipeline **must** have unit or integration test coverage.
-   **CI/CD:** The `pre-commit` hooks will run on every commit to enforce linting and formatting. A full test suite should be run before any major feature merge.
-   **Mocking:** External services, especially the OpenAI API, **must** be mocked in tests to ensure they are fast, deterministic, and do not incur costs. Use `pytest`'s `monkeypatch` fixture or a similar library.
-   **Test Data:** A small set of Creative Commons (CC0) licensed audio files and corresponding lyric examples must be included in the `/tests/data/` directory to be used in integration and golden tests.

---

## 5. Developer Workflow

1.  **Write Code:** Implement a new feature or fix a bug.
2.  **Write Tests:** Create corresponding unit or integration tests that validate the new code.
3.  **Run Tests Locally:** Run `pytest` to ensure all tests pass, including the new ones.
4.  **Commit:** Stage changes and commit. The `pre-commit` hooks will automatically run, and the commit will be blocked if any checks fail.
5.  **Push:** Once all tests and hooks pass, push the code to the repository.

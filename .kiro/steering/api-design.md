# API Design Steering: Music→Art Cover Generator

**Document Purpose:** This document specifies the API contract for the backend service. It defines all endpoints, request/response schemas, and error handling protocols. Kiro CLI agents must conform strictly to this design when implementing the FastAPI application.

---

## 1. General Principles

-   **Framework:** The API will be built using **FastAPI**.
-   **Documentation:** FastAPI's automatic OpenAPI (`/docs`) and ReDoc (`/redoc`) documentation must be enabled and functional.
-   **Statelessness:** All endpoints must be stateless. No session data or user state is to be stored on the server between requests.
-   **Data Format:** All data exchange will use JSON, except for the file upload which uses `multipart/form-data`.

---

## 2. Endpoints

For the MVP, there is only one primary endpoint.

### Generate Cover Art

-   **Endpoint:** `POST /generate`
-   **Description:** Accepts an audio file and optional lyrics, processes them through the full analysis and generation pipeline, and returns the resulting cover art images.
-   **Request Content-Type:** `multipart/form-data`

#### Request Fields

| Field Name | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `file` | Binary | **Yes** | The user's uploaded audio file (MP3, WAV, FLAC, OGG, AAC). |
| `lyrics` | String | No | Optional, user-pasted song lyrics. |
| `options` | JSON String | No | Optional JSON object for overriding default generation parameters. See schema below. |

#### Options JSON Schema

If provided, the `options` field must be a JSON string with the following structure:

```json
{
  "variations": "integer (default: 3)",
  "abstraction_level": "'literal' | 'stylized' | 'abstract' (default: 'stylized')",
  "color_override": "string (hex format, e.g., '#2a4b8d', optional)"
}
```

#### Success Response (200 OK)

The response will be a JSON object containing the status and the generated images. For the MVP, images will be returned as inline Base64 strings.

```json
{
  "request_id": "uuid",
  "status": "complete",
  "images": [
    {
      "id": "uuid",
      "base64": "string (Base64 encoded image data)",
      "prompt_summary": "string (A short explanation of the creative choices)",
      "theme_color_hex": "string (e.g., '#2a4b8d')"
    }
  ]
}
```

*Note: The `request_id` should be a unique identifier generated for each request to aid in logging and debugging.*

#### Processing Response (202 Accepted - *Optional*)

While the MVP will use a synchronous response with `BackgroundTasks`, a future-proof design might include a 202 response for long-running tasks. For this hackathon, a direct 200 OK response after the background task completes is sufficient and expected.

---

## 3. Error Handling

The API must return standard HTTP status codes with a consistent JSON error body to provide clear feedback to the client.

#### Error Response Body

```json
{
  "error": {
    "code": "string (e.g., 'invalid_file_type')",
    "message": "string (A human-readable error message)"
  }
}
```

#### Standard Error Codes

| Status Code | Meaning | When to Use |
| :--- | :--- | :--- |
| `400 Bad Request` | The client sent an invalid request. | Missing `file` field, invalid JSON in `options`, unsupported `abstraction_level`, etc. |
| `413 Payload Too Large` | The uploaded audio file exceeds the size limit. | When the audio file size is greater than the configured maximum (e.g., 20 MB). |
| `422 Unprocessable Entity` | The request was well-formed but semantically incorrect. | FastAPI will use this automatically for Pydantic validation errors. |
| `500 Internal Server Error` | An unexpected error occurred on the server. | Any unhandled exception in the processing pipeline (e.g., a model fails to load, FFmpeg crashes). |

---

## 4. Security & Validation

-   **File Uploads:** All uploaded files must be sanitized. Use `python-magic` to verify the file type from its binary content, not just the filename extension.
-   **Input Validation:** Use Pydantic schemas to rigorously validate all incoming data, including the `options` JSON and the content of the `lyrics` field.
-   **Content Policy:** Before sending any generated text to the OpenAI API, check the user-provided lyrics for violations of the OpenAI Content Policy.

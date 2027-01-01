# Project memory

## Product intent & audience

- Python automation project (no web app, no package.json) that runs entirely on GitHub Actions: daily auto-generation and publishing of short AI-made Arabic children's stories as videos to a Facebook page.
- Pipeline: Gemini (`gemini-2.5-flash`) generates a ~45-word Arabic (fully vocalized / مشكول) moral story as JSON (`title`, `story`, `video_prompt`) → Wan2.1 (Hugging Face Space `Wan-AI/Wan2.1`) generates a 3D Pixar-style clip → tmpfiles.org temporary upload → JSON2Video renders vertical video with Arabic TTS narration (`ar-EG-SalmaNeural`, Egyptian voice) → Facebook Graph API video publish to a page.
- Audience: Arabic-speaking families/children; content is religious stories with ethical morals.

## Brand personality & voice

- Child-friendly, warm, fun, moral-driven storytelling.
- Social captions in Arabic with hashtags like #قصص_اطفال #قصص_دينية #عبرة.

## Visual design & UX direction

- Output video style: 3D Pixar-style animation, cute cartoon characters, vibrant colors, child-friendly, cinematic lighting, smooth motion; vertical (portrait) resolution, high quality.
- No UI exists or is planned; nothing visible in Bolt preview (expected — project targets GitHub Actions).

## Decisions, constraints & rationale

- Only two files allowed: `main.py` and `.github/workflows/auto_publish.yml`; web scaffolding/default starter files were removed.
- Workflow: daily cron at 17:00 UTC plus manual `workflow_dispatch`; Python 3.11 on ubuntu-latest; deps installed inline via pip (`google-genai`, `gradio_client`, `requests`).
- All credentials are GitHub repo secrets, never stored in files. Required secrets: GEMINI_API_KEY, HF_TOKEN, JSON2VIDEO_API_KEY, FB_PAGE_ID, FB_ACCESS_TOKEN (references kept; values must never be written to memory or files).
- JSON2Video render is polled asynchronously until status `done`/`error`; AI video uses temp file hosting (tmpfiles.org with `/dl/` direct-link rewrite) as an intermediate.
- Facebook publish uses Graph API v21.0 `file_url` video posting.

## Open questions & assumptions

- Assumed tmpfiles.org link lifetime is sufficient before JSON2Video fetches the source clip.
- Assumed Wan2.1 Space returns a local video path or direct video result; behavior if the Space queues/fails is unhandled (no retry logic).
- Arabic TTS relies on JSON2Video's `ar-EG-SalmaNeural` voice availability.
- Facebook API responses are only printed, not validated; failure handling for publish step is not yet implemented.
- Cron timing (17:00 UTC) was chosen without stated rationale; may need adjustment for target-audience peak times.
# Research Wave 4: Claude's Code Generation Capabilities & Limits (verified)

## CLAUDE ARTIFACTS (verified facts)
Sources: AI Wiki; LearnLLM; Claude Code Docs; claudefa.st; eesel AI.

- Launched June 20 2024 with Claude 3.5 Sonnet. Interactive output window rendering code/docs/SVG/React live.
- Generated artifact types: HTML (self-contained, inline CSS/JS or Tailwind CDN), SVG, React, documents, code, CSV, diagrams.
- **Hard constraints for artifacts:**
  - No external requests (CSP blocks external scripts, stylesheets, fonts, images, fetch/XHR/WebSocket). Images must be data URIs.
  - No backend. Cannot store form input, authenticate, call API at view time.
  - Single page. Relative links don't resolve → use in-page anchors.
  - File types: .html, .htm, .md. Size limit 16 MiB (big embedded images cause failures).
  - Self-containment: must be understandable without chat context. Reusability: likely to be edited/reused.
- June 25 2025: artifacts can call Claude via `window.claude.complete()` (browser-side API) → small AI apps. Inference billed to viewer's account.
- July 17 2025: file uploads into artifacts; MCP connections; persistent storage (20 MB text-only).
- Claude Code artifacts (Team/Enterprise beta): publish live interactive page from session; strict CSP; no backend; updates in place; version history.

## IMPLICATIONS FOR OUR SYSTEM
- The cinematic engine Claude builds MUST be **self-contained single-page or modular-but-bundled** HTML+JS. No CDN dependencies unless allowed (Tailwind CDN OK in artifacts, but safer to inline). For our workspace deliverable, we build modular ES modules + an index.html that works offline.
- Heavy backend, asset pipelines, training → out of scope. Everything procedural/code-generated.
- Token cost: styled pages cost more output tokens. Prefer SVG/HTML/CSS over raster; avoid huge inline data URIs.
- **Claude cannot "see" rendered output** by default — it writes code, not pixels. Therefore the system must (a) make intent explicit as data, (b) include a headless QA harness Claude CAN run (Node) to validate continuity/asset/timing without a visual, and (c) emit deterministic, inspectable frames (e.g., render to offscreen canvas snapshot or numeric framebuffer) that a test can assert against. This is the crux of "prevent mistakes": never trust compiles.

## CLAUDE AS CODE AUTHOR (engineering limits to design around)
- Claude produces code that compiles but can still be logically wrong (wrong math, off-by-one timing, inconsistent state). Mitigation: pure functions, deterministic data, unit-testable modules, explicit schemas.
- Claude benefits from: precise schemas, examples, constraints, and a "contract" per module. Our architecture enforces typed-ish data shapes and validation.
- Long tasks: divide into phases, consolidate. Claude should generate data (blueprint) first, code second, then iterate via QA.

## RECOMMENDED WORKFLOW (Code-to-Video via Claude)
1. Story → structured blueprint (JSON schema) — Claude writes data, validated by schema.
2. Blueprint → compiled shot list + timeline — deterministic transform.
3. Per-module code (rig, camera, lighting, renderer) — each independently testable.
4. Headless QA (Node) on blueprint + compiled output: continuity, asset registry, timing, anatomy sanity.
5. Visual QA: render frames (Canvas/WebGL) to snapshot; compare shots; human/Claude inspect.
6. Correct → re-run QA → until gates pass.

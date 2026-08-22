# Automotive Parts Detection

An industrial inspection console for automotive component recognition, confidence ranking, and service planning. The project pairs a hardened Flask API with a workshop-focused interface for upload and camera capture.

## Product Features

- Upload or capture JPEG, PNG, or WebP inspections up to 12 MB.
- Validate files using magic bytes, extension compatibility, MIME metadata, and image decoding.
- Rank detected components with confidence meters, repair guidance, service estimates, and downloadable JSON reports.
- Match supported part descriptions through language triage.
- Reveal model status explicitly and use deterministic inspection fallback when trained weights are absent.
- Preserve accessibility with visible focus, 44px minimum controls, semantic landmarks, and reduced-motion support.

## Interface

The Torque Bay interface uses an industrial dark palette, Bricolage Grotesque, condensed display headings, monospaced operational metadata, staged progress, and staggered report reveals. It is intentionally distinct from the traffic emergency console in this portfolio.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Model mode, supported class count, upload limit |
| POST | `/api/detect` | Validated multipart image inspection |
| POST | `/api/text` | Supported component language matching |

Successful detection returns ranked detections, service checklists, inference source, and image metadata. Validation failures return stable HTTP 400 responses; service failures return HTTP 503 without exposing stack traces.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd src
python app.py
```

Open `http://localhost:5000`.

## Tests

```bash
npm test
```

The suite covers empty, oversized, malformed, extension-spoofed, MIME-mismatched, and undecodable uploads plus deterministic output, ranking, text normalization, health, asset delivery, and API failure contracts.

## Model Integration

Place a YOLO-compatible artifact at `models/best.pt`. The application loads it automatically and reports `trained-model`; otherwise it remains in clearly labeled deterministic-demo mode. The repository intentionally does not commit large weights or datasets.

## Production Deployment

Vercel hosts the demo API and deterministic fallback in one Flask application. Full production inference requires deploying the model artifact to a persistent container or object-storage-backed service with enough memory and setting `models/best.pt`; serverless functions are not suitable for large YOLO weights or long cold starts. Configure CORS origins before public deployment. The linked project is named `automotive-parts-detection`.

After the deployment quota resets, build and deploy with one command from this repository root:

```bash
npm test && vercel build --yes && vercel deploy --prebuilt --prod --yes
```

Smoke-check `GET /`, `/assets/app.css`, `/assets/app.js`, `GET /api/health`, and `POST /api/text` with `"brake rotor noise"`. Desktop and mobile upload flows must complete without console failures, and all controls must remain at least 44 pixels tall.

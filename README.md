# RetailSpeakAI

Voice and text ordering for kiryana (grocery) stores in Urdu, Roman Urdu and English.
A customer says or types "do kilo chawal aur ek dozen anday"; the app understands it,
checks that the products exist in the store catalog, and places the order.

## Parts of the project

| Part | Folder | What it does |
|---|---|---|
| Backend (FastAPI) | `nlu-half` | Understands the order, matches products, checks stock, saves orders |
| Frontend (Next.js) | `retailai-next` | Customer pages and owner portal |
| Database | PostgreSQL + pgvector | Products, customers, orders |
| Cache | Redis | Remembers the current chat session |
| Design reference | `Retailspeak_AI_Base_Foundation` | Not run. Kept as design reference |

## How the parts connect

```mermaid
flowchart LR
  C[Customer: voice or text] --> F[retailai-next - Next.js]
  F -->|WebSocket voice, REST| B[nlu-half - FastAPI]
  B --> R[(Redis - chat session)]
  B --> D[(PostgreSQL + pgvector)]
  B --> G[Groq - speech and LLM]
  F -->|login| A[AWS Cognito]
  O[Owner portal] -->|GET /v1/orders, GET /v1/owner/products| B
```

## Requirements

Docker Desktop and Git. Node 20+ and Python 3.11+ are only needed to run without Docker.

## How to run

```bash
git clone https://github.com/Muqadas-Fatima/RetailSpeakAI.git
cd RetailSpeakAI
git checkout dev
docker compose up --build
```

Frontend: http://localhost:3000. Backend: http://localhost:8000 (API docs at /docs).
Backend settings are described in `nlu-half/.env.example` and `nlu-half/README.md`.

To run the frontend alone on your laptop:

```bash
cd retailai-next
npm install
npm run dev
```

## Environment variables (names only, never commit values)

Frontend (`retailai-next/.env.local`):

| Variable | Meaning |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend HTTP address (http://localhost:8000) |
| `NEXT_PUBLIC_VOICE_WS_URL` | Backend WebSocket address (ws://localhost:8000) |
| `NEXT_PUBLIC_STORE_ID` | Store id used by the pages (11111111-1111-1111-1111-111111111111) |
| `NEXT_PUBLIC_OWNER_LIVE` | `true`: owner orders and inventory read the real backend. Default `false`: demo data |
| `NEXT_PUBLIC_COGNITO_REGION`, `NEXT_PUBLIC_COGNITO_USER_POOL_ID`, `NEXT_PUBLIC_COGNITO_CLIENT_ID`, `NEXT_PUBLIC_COGNITO_DOMAIN` | AWS Cognito login |
| `NEXT_PUBLIC_COGNITO_REDIRECT_SIGN_IN`, `NEXT_PUBLIC_COGNITO_REDIRECT_SIGN_OUT` | Login redirect addresses |

Backend: see `nlu-half/.env.example`.

## API list

| Endpoint | What it does | Who can use it |
|---|---|---|
| `POST /v1/orders` | Place and save a confirmed order | customer, service |
| `GET /v1/orders?store_id=` | List orders (customer: own orders, owner: all) | customer, service, owner |
| `GET /v1/orders/{id}` | Show one order | customer (own), owner |
| `GET /v1/owner/products?store_id=` | Full inventory with stock levels | owner |

All endpoints need an AWS Cognito token. The owner endpoints need the role `owner`.

## Owner portal: what is real and what is demo

- **Connected to the backend in code:** owner orders (`GET /v1/orders`) and owner inventory
  (`GET /v1/owner/products`). The mapping code is in `retailai-next/src/lib/owner/api.ts`
  and the switch is in `retailai-next/src/lib/owner/records.ts`.
- **Demo data:** khata, suppliers, riders, purchase orders, demand forecast and voice analytics.
- With `NEXT_PUBLIC_OWNER_LIVE=false` (default) every owner page uses demo data.

## Testing

- End-to-end checklist: [TEST_CHECKLIST.md](TEST_CHECKLIST.md)
- Demo sentences and speaking script: [DEMO_SCRIPT.md](DEMO_SCRIPT.md)
- Steps to switch the owner pages to real data: [docs/GO_LIVE_CHECKLIST.md](docs/GO_LIVE_CHECKLIST.md)
- Backend tests: `nlu-half/tests`

## Known limits

- Real login needs AWS Cognito values. Live testing of the owner pages needs them.
- The backend stores only the order stage CONFIRMED, so real orders show as "New" in the owner list.
- Owner status changes, rider assignment and stock adjustments change demo state only. They do not write to the database.
- Voice ordering and the owner endpoints require a real Cognito token.

## Future Work

- Khata (customer credit ledger), suppliers, riders, purchase orders, demand forecast and voice analytics backed by real data.
- Save order status changes (accepted, preparing, ready, dispatched, delivered) in the backend.
- Write stock adjustments from the owner inventory page to the database.
- WhatsApp ordering: a webhook `POST /v1/whatsapp/webhook` that sends incoming text into the same order pipeline and replies.
- Complete the backup speech engine (AWS Transcribe) for when Groq is unavailable.
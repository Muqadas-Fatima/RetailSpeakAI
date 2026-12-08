# RetailSpeakAI
Voice and text ordering for kiryana stores (Urdu, Roman Urdu, English).

## Parts of the project
- nlu-half: backend (FastAPI)
- retailai-next: frontend (Next.js)
- PostgreSQL (pgvector) and Redis
- Retailspeak_AI_Base_Foundation: design reference only, not run

## Requirements
Docker Desktop, Git (Node 20+ and Python 3.11+ only if running without Docker)

## How to run
(M3 will give the final steps. For now: docker compose up)

## Environment variables
(fill from nlu-half/.env.example and retailai-next/.env.example)

## API list
- POST /v1/orders: place an order
- GET /v1/orders: list my orders (owner sees all)
- GET /v1/orders/{id}: show one order

## How the parts connect
(picture later)

## Owner portal: what is real and what is demo
- Real (Week 1): owner orders, owner inventory
- Demo data (Future Work): khata, suppliers, riders, forecast,
  purchase orders, voice analytics
- Owner data layer: retailai-next/src/lib/owner/records.ts

## Known limits
Owner status changes and stock adjustments do not yet write to the database. 

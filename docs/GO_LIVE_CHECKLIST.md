# Go-live checklist for owner pages (M4)

Use this the day AWS Cognito is available. It switches the owner orders and
inventory pages from demo data to the real backend.

## Needed from M3
- 4 frontend values: region, user pool id, app client id, domain
  (the region must match the backend, default me-south-1)
- An owner login whose token has the role "owner"
  (custom:role or Cognito group "owner")

## Steps
1. Put the values in retailai-next/.env.local and set NEXT_PUBLIC_OWNER_LIVE=true
2. Start the backend: docker compose up --build db redis backend
3. Start the frontend: cd retailai-next; npm run dev
4. Place one confirmed order as a customer
5. Log in as owner, open /owner/orders and /owner/inventory
6. Press F12 > Network: check the orders and owner/products responses

## If something fails
| Message | Fix |
|---|---|
| You are not signed in | Cognito values missing or login failed |
| Only the owner can see this page | Role name mismatch (custom:role or group "owner") |
| Server is not reachable | Backend not running or wrong NEXT_PUBLIC_API_URL |
| Request failed (422) | Wrong NEXT_PUBLIC_STORE_ID |
| Empty list | Order not confirmed, or no seed products |
| Wrong fields | Fix the mapper in retailai-next/src/lib/owner/api.ts |

## Fallback
Set NEXT_PUBLIC_OWNER_LIVE=false to go back to demo data at any time.
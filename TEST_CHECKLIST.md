# End-to-end test checklist

Date: 2026-12-22  Tester: <HAMNA> (Member 4)
Branch tested: dev (owner pages) with NEXT_PUBLIC_OWNER_LIVE=false

Result words: **Pass** = I saw it work. **Code only** = written and checked by lint/compile,
not run against a live login. **Not tested** = reason given.

## A. Owner portal (M4 area)

| # | Step | Expected | Result | Notes |
|---|---|---|---|---|
| 1 | Owner pages compile | `npx tsc --noEmit` prints no errors | Pass | |
| 2 | Lint on my files | 0 errors on `api.ts` and `records.ts` | Pass | 2 warnings, 0 errors |
| 3 | Owner orders page, demo data | Orders list opens, search and filters work | Not tested: login needs Cognito | |
| 4 | Owner inventory page, demo data | Products list opens | Not tested: login needs Cognito |  |
| 5 | Owner orders reads `GET /v1/orders` | Real orders listed | Code only | Mapper written from M1's `orders.py`; live test needs Cognito |
| 6 | Owner inventory reads `GET /v1/owner/products` | Real products and stock listed | Code only | Mapper written from M1's `owner.py` and `catalog.py`; live test needs Cognito |
| 7 | Switch back to demo data | `NEXT_PUBLIC_OWNER_LIVE=false` shows demo data | Not tested: login needs Cognito | |

## B. Needs the full system and AWS Cognito login

| # | Step | Expected | Result | Notes |
|---|---|---|---|---|
| 8 | `docker compose up --build` starts everything | All services run | Not tested | Compose is M3's area; not run by M4 |
| 9 | Log in as customer and as owner | Lands on the home / owner page | Not tested | Cognito values not available |
| 10 | Type "do kilo chawal aur ek dozen anday" | Eggs in cart, rice question asked | Not tested | Needs login and backend |
| 11 | Answer the rice question | Rice added with price | Not tested | Needs login and backend |
| 12 | Order 1000 eggs | Polite refusal | Not tested | Needs login and backend |
| 13 | Confirm the order | Order number shown | Not tested | Needs login and backend |
| 14 | Order in customer history | New order listed | Not tested | Needs login and backend |
| 15 | Same order in owner orders page | Order listed | Not tested | Needs Cognito owner token |
| 16 | Owner inventory real stock | Stock reduced after order | Not tested | Needs Cognito owner token |

## Notes / bugs found

- Backend tests by M1 exist in `nlu-half/tests` (orders, catalog, security, persistence); not run by M4.
- Real orders show status "New" because the backend stores only the stage CONFIRMED.
- Rows 8 to 16 will be run with `docs/GO_LIVE_CHECKLIST.md` once Cognito values are available.
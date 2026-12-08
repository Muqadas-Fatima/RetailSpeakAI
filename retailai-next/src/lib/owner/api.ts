/**
 * Real-backend helpers for the owner pages (M4).
 * records.ts calls these when NEXT_PUBLIC_OWNER_LIVE=true.
 * Field names follow the list sent to M1; adjust the mappers if M1 differs.
 */
import { getAccessToken } from "@/lib/cognito";
import type { InventoryRecord, OrderChannel, OwnerOrder } from "@/lib/owner/records";

// TODO: confirm with M2/M3 which env variable holds the backend HTTP address.
const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function ownerGet<T>(path: string): Promise<T> {
  const token = await getAccessToken();
  if (!token) throw new Error("You are not signed in.");

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      headers: { Authorization: `Bearer ${token}` },
    });
  } catch {
    throw new Error("Server is not reachable. Is the backend running?");
  }

  if (res.status === 401) throw new Error("Session expired. Please sign in again.");
  if (res.status === 403) throw new Error("Only the owner can see this page.");
  if (!res.ok) throw new Error(`Request failed (${res.status}).`);
  return (await res.json()) as T;
}

type BackendOrder = {
  order_id: string;
  order_number?: string;
  stage?: string;
  total_amount?: number;
  confirmed_at?: string | null;
  created_at?: string;
  item_count?: number;
  customer_name?: string | null;
  channel?: string;
};

/** Backend stage -> owner portal status. Unknown stages show as "new". */
const STAGE_TO_STATUS: Record<string, string> = {
  pending_validation: "new",
  confirmed: "new",
};

type BackendProduct = {
  id: string;
  productName: string;
  sku?: string;
  category?: string;
  onHand: number;
  unit?: string;
  reorderLevel?: number;
  status?: string;
  updatedAt?: string;
};

function toChannel(value: string | undefined): OrderChannel {
  return value === "voice" || value === "chat" || value === "counter" ? value : "app";
}

export function toOwnerOrder(o: BackendOrder): OwnerOrder {
  const stage = (o.stage ?? "").toLowerCase();
  return {
    id: o.order_id,
    reference: o.order_number ?? o.order_id.slice(0, 8).toUpperCase(),
    customerName: o.customer_name ?? "Customer",
    channel: toChannel(o.channel),
    itemCount: o.item_count ?? 0,
    total: `Rs ${(o.total_amount ?? 0).toLocaleString("en-PK")}`,
    status: STAGE_TO_STATUS[stage] ?? "new",
    placedAt: o.confirmed_at ?? o.created_at ?? new Date().toISOString(),
    riderName: null,
  };
}

export function toInventoryRecord(p: BackendProduct): InventoryRecord {
  const reorder = p.reorderLevel ?? 0;
  return {
    id: p.id,
    productName: p.productName,
    sku: p.sku ?? "",
    category: p.category ?? "",
    onHand: p.onHand,
    unit: p.unit ?? "pcs",
    reorderLevel: reorder,
    status:
      p.status ?? (p.onHand <= 0 ? "out_of_stock" : p.onHand <= reorder ? "low" : "in_stock"),
    updatedAt: p.updatedAt ?? new Date().toISOString(),
  };
}

const STORE_ID =
  process.env.NEXT_PUBLIC_STORE_ID ?? "11111111-1111-1111-1111-111111111111";

export async function fetchLiveOrders(): Promise<OwnerOrder[]> {
  const data = await ownerGet<{ orders: BackendOrder[]; count: number }>(
    `/v1/orders?store_id=${STORE_ID}&limit=200`,
  );
  return data.orders.map(toOwnerOrder);
}
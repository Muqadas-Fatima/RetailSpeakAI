/**
 * Real-backend helpers for the owner pages (M4).
 * records.ts calls these when NEXT_PUBLIC_OWNER_LIVE=true.
 * Field names follow the list sent to M1; adjust the mappers if M1 differs.
 */
import { getAccessToken } from "@/lib/cognito";
import type { InventoryRecord, OrderChannel, OwnerOrder } from "@/lib/owner/records";

// Backend address from M3: http://localhost:8000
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
  product_id: string;
  name_en: string;
  category?: string | null;
  unit?: string | null;
  in_stock_qty: number;
  low_stock_threshold?: number | null;
  is_active?: boolean;
  updated_at?: string | null;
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
  const qty = Number(p.in_stock_qty ?? 0);
  const reorder = Number(p.low_stock_threshold ?? 0);
  let status = "in_stock";
  if (qty <= 0) status = "out_of_stock";
  else if (reorder > 0 && qty <= reorder / 2) status = "critical";
  else if (reorder > 0 && qty <= reorder) status = "low";
  return {
    id: p.product_id,
    productName: p.name_en,
    sku: p.product_id.slice(0, 8).toUpperCase(),
    category: p.category ?? "",
    onHand: qty,
    unit: p.unit ?? "pcs",
    reorderLevel: reorder,
    status,
    updatedAt: p.updated_at ?? new Date().toISOString(),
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

export async function fetchLiveInventory(): Promise<InventoryRecord[]> {
  const all: InventoryRecord[] = [];
  const pageSize = 200;
  for (let offset = 0; offset < 5000; offset += pageSize) {
    const data = await ownerGet<{ products: BackendProduct[]; count: number }>(
      `/v1/owner/products?store_id=${STORE_ID}&limit=${pageSize}&offset=${offset}`,
    );
    all.push(...data.products.map(toInventoryRecord));
    if (data.products.length < pageSize) break;
  }
  return all;
}
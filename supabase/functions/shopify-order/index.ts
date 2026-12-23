// ExamSim – Shopify order function (Supabase Edge Function "shopify-order").
// Shopify calls it for "Order payment" (orders/paid) and, optionally, "Order cancellation" (orders/cancelled).
// It checks Shopify's signature, keeps only exam-simulator items (SKU ending in -SIM), and asks the
// database to give (or end) access. Everything else about the order is ignored and not stored.
//
// Settings (Supabase -> Edge Functions -> shopify-order):
//   - "Verify JWT" (Enforce JWT verification): OFF  (Shopify cannot send a Supabase token)
//   - Secret SHOPIFY_WEBHOOK_SECRET = the signing key shown in Shopify -> Settings -> Notifications -> Webhooks
//   SUPABASE_URL and the project's secret key are provided by Supabase automatically:
//   the new secret key (SUPABASE_SECRET_KEYS, "default") is used when it exists, otherwise the
//   legacy SUPABASE_SERVICE_ROLE_KEY (Supabase is retiring the legacy keys in 2027).
import { createClient } from 'npm:@supabase/supabase-js@2';

function adminKey(): string {
  try {
    const keys = JSON.parse(Deno.env.get('SUPABASE_SECRET_KEYS') ?? '{}');
    if (keys && typeof keys.default === 'string' && keys.default) return keys.default;
  } catch (_) { /* fall back to the legacy key */ }
  return Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '';
}

const SECRET = Deno.env.get('SHOPIFY_WEBHOOK_SECRET') ?? '';
const db = createClient(Deno.env.get('SUPABASE_URL') ?? '', adminKey(), {
  auth: { persistSession: false, autoRefreshToken: false },
});

const text = (s: string, status = 200) => new Response(s, { status, headers: { 'content-type': 'text/plain' } });

// Shopify signs the raw body with HMAC-SHA256 and sends it base64-encoded in X-Shopify-Hmac-Sha256.
async function signatureOk(raw: Uint8Array, header: string | null): Promise<boolean> {
  if (!SECRET || !header) return false;
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const mac = new Uint8Array(await crypto.subtle.sign('HMAC', key, raw));
  const expected = btoa(String.fromCharCode(...mac));
  if (expected.length !== header.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ header.charCodeAt(i);
  return diff === 0;
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return text('ExamSim Shopify order function is running.');
  const raw = new Uint8Array(await req.arrayBuffer());
  if (!(await signatureOk(raw, req.headers.get('x-shopify-hmac-sha256')))) return text('Invalid signature', 401);

  let order: Record<string, any>;
  try { order = JSON.parse(new TextDecoder().decode(raw)); } catch { return text('Not JSON', 400); }

  const items = (Array.isArray(order.line_items) ? order.line_items : [])
    .map((li: Record<string, any>) => ({ sku: String(li.sku ?? '').trim(), title: String(li.title ?? ''), quantity: Number(li.quantity ?? 1) }))
    .filter((i: { sku: string }) => /-SIM$/i.test(i.sku));
  if (!items.length) return text('Ignored: no exam-simulator items');

  const orderId = String(order.id ?? '');
  const topic = req.headers.get('x-shopify-topic') ?? '';
  if (topic === 'orders/cancelled') {
    const { data, error } = await db.rpc('process_shopify_cancel', { p_order_id: orderId });
    if (error) { console.error(error); return text('Database error', 500); }
    return text(String(data));
  }

  const email = String(order.email || order.contact_email || order.customer?.email || '').trim().toLowerCase();
  const { data, error } = await db.rpc('process_shopify_order', {
    p_order_id: orderId, p_order_name: String(order.name ?? ''), p_email: email, p_items: items,
  });
  // A 500 makes Shopify retry (up to 8 times over 4 hours).
  if (error) { console.error(error); return text('Database error', 500); }
  return text(String(data));
});

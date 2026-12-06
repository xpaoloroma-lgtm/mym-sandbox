// AVVISI SUL TELEFONO della Sandbox (6/12/2026).
// GET  → la chiave pubblica che il browser usa per iscriversi agli avvisi.
// POST {titolo, testo, url, ruolo} → manda l'avviso a tutti gli iscritti con quel ruolo (oggi: "admin").
// Le chiavi per firmare gli avvisi stanno nella tabella push_chiavi: si creano da sole la prima volta e non escono mai da qui.
// Risponde solo a chi è entrato nella Sandbox con l'account dello studio.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import * as webpush from "jsr:@negrel/webpush@0.5.0";

const STAFF = "mymovement.staff@gmail.com";
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });

const URL_SB = Deno.env.get("SUPABASE_URL")!;
const db = createClient(URL_SB, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

let chiavi: CryptoKeyPair | null = null;
async function prendiChiavi(): Promise<CryptoKeyPair> {
  if (chiavi) return chiavi;
  const { data } = await db.from("push_chiavi").select("vapid").eq("id", 1).maybeSingle();
  if (data?.vapid) {
    chiavi = await webpush.importVapidKeys(data.vapid, { extractable: false });
    return chiavi;
  }
  const nuove = await webpush.generateVapidKeys({ extractable: true });
  const esportate = await webpush.exportVapidKeys(nuove);
  const { error } = await db.from("push_chiavi").insert({ id: 1, vapid: esportate });
  if (error) { // un'altra chiamata le ha create nello stesso momento: si usano quelle
    const { data: d2 } = await db.from("push_chiavi").select("vapid").eq("id", 1).single();
    chiavi = await webpush.importVapidKeys(d2!.vapid, { extractable: false });
    return chiavi;
  }
  chiavi = nuove;
  return chiavi;
}

async function chiEntra(req: Request): Promise<string | null> {
  const t = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  if (!t) return null;
  const { data } = await db.auth.getUser(t);
  return data?.user?.email ?? null;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  try {
    if ((await chiEntra(req)) !== STAFF) return json({ errore: "non autorizzato" }, 401);
    const k = await prendiChiavi();
    if (req.method === "GET") return json({ chiave: await webpush.exportApplicationServerKey(k) });
    if (req.method !== "POST") return json({ errore: "metodo" }, 405);

    const b = await req.json().catch(() => ({}));
    const ruolo = String(b.ruolo || "admin");
    const messaggio = JSON.stringify({
      titolo: String(b.titolo || "Sandbox").slice(0, 120),
      testo: String(b.testo || "").slice(0, 300),
      url: String(b.url || "./"),
      etichetta: String(b.etichetta || "sandbox"),
      numero: Number.isFinite(b.numero) ? b.numero : null,
    });
    const app = await webpush.ApplicationServer.new({ contactInformation: "mailto:" + STAFF, vapidKeys: k });
    const { data: iscritti } = await db.from("push_iscrizioni").select("endpoint, abbonamento").eq("ruolo", ruolo);
    let mandati = 0, tolti = 0;
    for (const r of iscritti || []) {
      try {
        await app.subscribe(r.abbonamento).pushTextMessage(messaggio, { ttl: 60 * 60 * 24 });
        mandati++;
      } catch (e) {
        // il telefono non è più iscritto (app tolta, permesso revocato): si cancella
        if (e instanceof webpush.PushMessageError && e.isGone()) {
          await db.from("push_iscrizioni").delete().eq("endpoint", r.endpoint); tolti++;
        }
      }
    }
    return json({ mandati, tolti, iscritti: (iscritti || []).length });
  } catch (e) {
    return json({ errore: String((e as Error)?.message || e) }, 500);
  }
});

/* ExamSim – private admin link (replaces the sign-in on the admin page).
   The admin page is opened once on each device with  admin.html#key=<20 letters and numbers>
   (older links have 64 and still work).
   The key is kept in this browser, removed from the address bar, and sent with every
   request as the "x-admin-key" header. The database (supabase/setup-admin-link.sql)
   only lets requests with a valid key see or change admin data.
   Without a key, the page shows "Page not found". Students keep signing in on the student link. */
(function () {
  const STORE = 'examsim.adminKey';
  const $app = document.getElementById('app');
  const h = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // 1. Take the key from the link, keep it in this browser, clear it from the address bar
  const m = location.hash.match(/(?:^#|&)key=([0-9a-f]{64}|[a-z0-9]{20})(?![0-9a-z])/i);
  if (m) {
    try { localStorage.setItem(STORE, m[1].toLowerCase()); } catch (e) { /* storage blocked */ }
    history.replaceState(null, '', location.pathname + location.search);
  }
  // Link pasted into a tab that already shows this page: only the #part changes, so reload to pick it up
  window.addEventListener('hashchange', () => { if (/(?:^#|&)key=/i.test(location.hash)) location.reload(); });
  const readKey = () => { try { return localStorage.getItem(STORE) || ''; } catch (e) { return ''; } };
  const forgetKey = () => { try { localStorage.removeItem(STORE); } catch (e) { /* storage blocked */ } };
  const key = readKey();

  function screen(title, body) {
    $app.innerHTML = `<header class="appbar"><span class="appbar__brand"><img class="appbar__logoimg" src="assets/team-academy-logo.png" alt="Team Academy"></span></header>
      <main class="page auth-page"><section class="card auth-card"><h1 class="card__title">${h(title)}</h1>
      <p class="muted">${body}</p></section></main>`;
    document.title = title;
  }
  const notFound = () => screen('Page not found', 'Check the address and try again.');

  const waiting = [];
  let ready = false;   // set once the database has accepted the key
  const AUTH = {
    client: null,
    user: { id: null, email: '' },
    profile: { role: 'admin', full_name: 'Team Academy' },
    isAdmin() { return true; },
    isStaff() { return true; },
    displayName() { return 'Team Academy'; },
    onSignedIn(cb) { if (ready) setTimeout(cb, 0); else waiting.push(cb); },
    /** "Remove from this device": forget the key in this browser only. */
    signOut() { forgetKey(); location.replace(location.pathname); }
  };
  window.ExamAuth = AUTH;

  if (!key) { notFound(); return; }
  const cfg = window.SUPABASE_CONFIG || {};
  if (!cfg.url || !cfg.publishableKey || !window.supabase || typeof window.supabase.createClient !== 'function') {
    screen('Could not load the database', 'Check your internet connection, then reload the page.');
    return;
  }
  AUTH.client = window.supabase.createClient(cfg.url, cfg.publishableKey, {
    auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false },
    global: { headers: { 'x-admin-key': key } }
  });

  // 2. Ask the database whether this key is valid, then open the dashboard
  AUTH.client.rpc('has_admin_key').then(({ data, error }) => {
    if (error) {
      screen('Admin link is not set up yet', 'In Supabase, run <code>supabase/setup-admin-link.sql</code> (SQL Editor), make your link, then open it again.'
        + `<br><span class="small">${h(error.message)}</span>`);
      return;
    }
    if (data !== true) { forgetKey(); screen('This admin link no longer works', 'Make a new private admin link in Supabase, then open it on this device.'); return; }
    ready = true;
    waiting.splice(0).forEach((cb) => cb());
  }, (err) => screen('Could not reach the database', h(err && err.message ? err.message : String(err))));
})();

'use strict';
// Keys and the session live only in this page's memory. Closing or reloading the page forgets them.
// The server checks every sign-in. This page never sees a token from Apple or Google.
(() => {
  const API = document.querySelector('meta[name="agentb-api"]').content;
  const PROVIDERS = {apple: ['Apple', 'https://appleid.apple.com'], google: ['Google', 'https://accounts.google.com']};
  const KINDS = {windows: 'Windows', linux: 'Linux', macos: 'Mac', ios: 'iPhone', android: 'Android', web: 'Browser'};
  const ERRORS = {
    invalid_code: 'That code is wrong or has expired. Check it, or start again.',
    invalid_session: 'You were signed out. Sign in again.',
    rate_limited: 'Too many tries. Wait a minute, then try again.',
    email_unavailable: 'We cannot send email right now. Try again later.',
    not_configured: 'This way to sign in is not available yet. Use another one.',
    account_disabled: 'This account is turned off. Write to inquiries@agentb.app.',
    device_capacity: 'This account has the most devices it can hold. Remove one in the app.',
    invalid_payload: 'Check what you entered and try again.',
  };
  const $ = (id) => document.getElementById(id);
  const utf8 = (text) => new TextEncoder().encode(text);
  const base64url = (bytes) => btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
  const hex = (bytes) => [...bytes].map((b) => b.toString(16).padStart(2, '0')).join('');
  const sha256 = async (bytes) => new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  let device, challenge, token, sequence, timer;

  function show(name) {
    clearTimeout(timer);
    for (const id of ['start', 'code', 'pending', 'account', 'deleted']) $(id).hidden = id !== name;
    $('confirm').hidden = true;
  }
  function notice(text) { $('notice').textContent = text || ''; $('notice').hidden = !text; }
  function forget() { device = challenge = token = undefined; sequence = 0; $('digits').value = ''; }

  async function newDevice() {
    const ed = await crypto.subtle.generateKey({name: 'Ed25519'}, false, ['sign', 'verify']);
    const x = await crypto.subtle.generateKey({name: 'X25519'}, false, ['deriveBits']);
    const raw = async (key) => new Uint8Array(await crypto.subtle.exportKey('raw', key));
    const edPublic = await raw(ed.publicKey), xPublic = await raw(x.publicKey);
    const id = hex((await sha256(new Uint8Array([...edPublic, ...xPublic]))).slice(0, 16));
    return {key: ed.privateKey, identity: {key_id: id, ed25519_public: base64url(edPublic), x25519_public: base64url(xPublic)}};
  }
  async function sign(...parts) {
    const digest = await sha256(utf8(parts.join('\0')));
    return base64url(new Uint8Array(await crypto.subtle.sign('Ed25519', device.key, digest)));
  }
  async function send(method, path, body, signed) {
    const text = body ? JSON.stringify(body) : '';
    const headers = body ? {'Content-Type': 'application/json'} : {};
    if (signed) {
      const number = String(++sequence);
      headers.Authorization = 'Bearer ' + token;
      headers['X-Agentb-Sequence'] = number;
      headers['X-Agentb-Signature'] = await sign('agentb/account-request/v1', token, number, method, path, hex(await sha256(utf8(text))));
    }
    let response;
    try {
      response = await fetch(API + path, {method, headers, body: text || undefined, credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer'});
    } catch { throw Object.assign(new Error('Could not reach the server. Check your connection and try again.'), {code: 'offline'}); }
    const answer = await response.json().catch(() => ({}));
    if (!response.ok) throw Object.assign(new Error(ERRORS[answer.error] || 'Something went wrong. Try again.'), {code: answer.error});
    return answer;
  }
  // One action at a time, with its error shown in one place.
  let busy = false;
  async function run(work) {
    if (busy) return;
    busy = true; notice('');
    const buttons = [...document.querySelectorAll('.account button')];
    buttons.forEach((b) => { b.disabled = true; });
    try { await work(); } catch (error) {
      if (error.code === 'invalid_session') { forget(); show('start'); }
      notice(error.code || error.name === 'NotSupportedError' ? (error.code ? error.message : 'This browser is too old to sign in safely. Update it or use the app.') : 'Something went wrong. Try again.');
    } finally { busy = false; buttons.forEach((b) => { b.disabled = false; }); }
  }
  const hello = async () => { device = await newDevice(); return {name: 'Web browser', kind: 'web', identity: device.identity}; };

  function askCode(text, link) {
    $('code-text').textContent = text;
    $('open-again').hidden = !link;
    if (link) { const a = $('open-again').firstChild; a.href = link.url; a.textContent = `Open ${link.name} sign-in again`; }
    show('code'); $('digits').focus();
  }
  async function withProvider(provider) {
    const [name, origin] = PROVIDERS[provider];
    // Open the tab during the click, or the browser blocks it.
    const tab = window.open('', '_blank');
    if (tab) tab.opener = null;
    try {
      const answer = await send('POST', '/v1/account/provider/start', {provider, ...await hello()});
      if (!answer.authorize_url) throw Object.assign(new Error(ERRORS.not_configured), {code: 'not_configured'});
      if (new URL(answer.authorize_url).origin !== origin) throw new Error('unexpected address');
      challenge = answer.challenge_id;
      if (tab) tab.location.replace(answer.authorize_url);
      askCode(`Sign in with ${name} in the new tab. It then shows a code, or tells you that one was emailed. Enter it here.`, {url: answer.authorize_url, name});
    } catch (error) { tab?.close(); throw error; }
  }
  async function withEmail() {
    const email = $('email').value.trim().toLowerCase();
    if (!$('email').checkValidity()) throw Object.assign(new Error('Enter your full email address.'), {code: 'input'});
    challenge = (await send('POST', '/v1/account/sign-in', {email, ...await hello()})).challenge_id;
    askCode(`We sent a code to ${email}. It works for 10 minutes.`);
  }
  async function verify() {
    const code = $('digits').value.trim();
    if (!/^\d{6}$/.test(code)) throw Object.assign(new Error('Enter the six digits of the code.'), {code: 'input'});
    const signature = await sign('agentb/account-verify/v1', challenge, code, device.identity.key_id);
    const answer = await send('POST', '/v1/account/verify', {challenge_id: challenge, code, signature});
    token = answer.token; sequence = 0; challenge = undefined; $('digits').value = '';
    await load();
  }
  async function load() {
    const account = await send('GET', '/v1/account', null, true);
    if (account.device_state !== 'approved') {
      show('pending');
      timer = setTimeout(() => run(load), 5000);
      return;
    }
    const {devices} = await send('GET', '/v1/account/devices', null, true);
    const day = (value) => new Date(value).toLocaleDateString(undefined, {dateStyle: 'medium'});
    $('who').textContent = account.email || 'None';
    $('methods').textContent = (account.sign_in || []).map((way) => PROVIDERS[way]?.[0] || 'Email code').join(', ');
    const plan = account.entitlement;
    $('plan').textContent = plan.plan === 'paid' ? 'Pro' + (plan.until ? `, until ${day(plan.until)}` : '') : 'Free';
    $('devices').replaceChildren(...devices.map((item) => {
      const row = document.createElement('li'), name = document.createElement('span'), detail = document.createElement('span');
      name.textContent = item.name;
      detail.textContent = item.identity.key_id === device.identity.key_id ? 'This browser'
        : `${KINDS[item.kind] || item.kind} · ${item.approved_at ? 'last seen ' + day(item.last_seen) : 'waiting for approval'}`;
      row.append(name, detail);
      return row;
    }));
    account.hasApple = (account.sign_in || []).includes('apple');
    $('account').dataset.apple = account.hasApple;
    show('account');
  }
  const actions = {
    restart: async () => { forget(); show('start'); },
    'sign-out': async () => { clearTimeout(timer); try { await send('DELETE', '/v1/account/session', null, true); } finally { forget(); show('start'); } },
    'ask-delete': async () => { $('confirm').hidden = false; $('confirm').scrollIntoView({block: 'nearest'}); },
    keep: async () => { $('confirm').hidden = true; },
    delete: async () => {
      const answer = await send('DELETE', '/v1/account', null, true);
      $('apple-left').hidden = !($('account').dataset.apple === 'true' && !answer.apple_revoked);
      forget(); show('deleted');
    },
  };
  document.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (button?.dataset.provider) run(() => withProvider(button.dataset.provider));
    else if (actions[button?.dataset.action]) run(actions[button.dataset.action]);
  });
  $('email-form').addEventListener('submit', (event) => { event.preventDefault(); run(withEmail); });
  $('code-form').addEventListener('submit', (event) => { event.preventDefault(); run(verify); });
  show('start');
})();

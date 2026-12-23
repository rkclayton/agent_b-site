'use strict';
// The server checks every sign-in and keeps the session in a cookie this page cannot read.
// This tab keeps only a one-time value, in sessionStorage, until the sign-in is finished.
(() => {
  const API = document.querySelector('meta[name="agentb-api"]').content + '/v1/account/web';
  const PROVIDERS = {apple: ['Apple', 'https://appleid.apple.com'], google: ['Google', 'https://accounts.google.com']};
  const KINDS = {windows: 'Windows', linux: 'Linux', macos: 'Mac', ios: 'iPhone', android: 'Android'};
  const ERRORS = {
    invalid_code: 'That code is wrong or has expired. Check it, or start again.',
    invalid_session: 'You were signed out. Sign in again.',
    fresh_sign_in_required: 'To delete the account, sign in again first. Then select Delete account within 10 minutes.',
    rate_limited: 'Too many tries. Wait a minute, then try again.',
    email_unavailable: 'We cannot send email right now. Try again later.',
    not_configured: 'This way to sign in is not available yet. Use another one.',
    account_disabled: 'This account is turned off. Write to inquiries@agentb.app.',
    invalid_payload: 'Check what you entered and try again.',
  };
  const $ = (id) => document.getElementById(id);
  const fail = (code, text) => Object.assign(new Error(text || ERRORS[code] || 'Something went wrong. Try again.'), {code});
  const base64url = (bytes) => btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
  let challenge;

  function show(name) {
    for (const id of ['start', 'code', 'account', 'deleted']) $(id).hidden = id !== name;
    $('confirm').hidden = true;
  }
  function notice(text) { $('notice').textContent = text || ''; $('notice').hidden = !text; }
  function forget() { challenge = undefined; sessionStorage.removeItem('verifier'); $('digits').value = ''; }

  async function send(method, path, body) {
    let response;
    try {
      response = await fetch(API + path, {method, headers: body ? {'Content-Type': 'application/json'} : {}, body: body && JSON.stringify(body), credentials: 'include', cache: 'no-store', referrerPolicy: 'no-referrer'});
    } catch { throw fail('offline', 'Could not reach the server. Check your connection and try again.'); }
    const answer = await response.json().catch(() => ({}));
    if (!response.ok) throw fail(answer.error || 'unknown');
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
      if (error.code === 'invalid_session' || error.code === 'fresh_sign_in_required') { forget(); show('start'); }
      notice(error.code ? error.message : 'Something went wrong. Try again.');
    } finally { busy = false; buttons.forEach((b) => { b.disabled = false; }); }
  }

  async function begin(method, email) {
    const verifier = base64url(crypto.getRandomValues(new Uint8Array(32)));
    const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier));
    const answer = await send('POST', '/start', {method, ...email && {email}, verifier_hash: base64url(new Uint8Array(hash))});
    sessionStorage.setItem('verifier', verifier);
    challenge = answer.challenge_id;
    return answer;
  }
  function askCode(text) { $('code-text').textContent = text; show('code'); $('digits').focus(); }
  async function withProvider(provider) {
    const {authorize_url: address} = await begin(provider);
    if (new URL(address).origin !== PROVIDERS[provider][1]) throw new Error('unexpected address');
    location.assign(address);
  }
  async function withEmail() {
    const email = $('email').value.trim().toLowerCase();
    if (!$('email').checkValidity()) throw fail('input', 'Enter your full email address.');
    await begin('email', email);
    askCode(`We sent a code to ${email}. It works for 10 minutes.`);
  }
  async function finish(code) {
    const account = await send('POST', '/finish', {challenge_id: challenge, code, verifier: sessionStorage.getItem('verifier') || ''});
    forget(); render(account);
  }
  async function verify() {
    const code = $('digits').value.trim();
    if (!/^\d{6}$/.test(code)) throw fail('input', 'Enter the six digits of the code.');
    await finish(code);
  }
  function render(account) {
    const day = (value) => new Date(value).toLocaleDateString(undefined, {dateStyle: 'medium'});
    const plan = account.entitlement || {}, devices = account.devices || [];
    $('who').textContent = account.email || 'None';
    $('methods').textContent = (account.sign_in || []).map((way) => PROVIDERS[way]?.[0] || 'Email code').join(', ');
    $('plan').textContent = plan.plan === 'paid' ? 'Pro' + (plan.until ? `, until ${day(plan.until)}` : '') : 'Free';
    $('no-devices').hidden = devices.length > 0;
    $('devices').replaceChildren(...devices.map((item) => {
      const row = document.createElement('li'), name = document.createElement('span'), detail = document.createElement('span');
      name.textContent = item.name;
      detail.textContent = `${KINDS[item.kind] || item.kind} · ${item.approved ? 'last seen ' + day(item.last_seen) : 'waiting for approval'}`;
      row.append(name, detail);
      return row;
    }));
    show('account');
  }
  const actions = {
    restart: async () => { forget(); show('start'); },
    'sign-out': async () => { await send('DELETE', '/session'); show('start'); },
    'ask-delete': async () => { $('confirm').hidden = false; $('confirm').scrollIntoView({block: 'nearest'}); },
    keep: async () => { $('confirm').hidden = true; },
    delete: async () => {
      const answer = await send('DELETE', '');
      $('apple-left').hidden = answer.apple_revoked !== false;
      show('deleted');
    },
  };
  document.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (button?.dataset.provider) run(() => withProvider(button.dataset.provider));
    else if (actions[button?.dataset.action]) run(actions[button.dataset.action]);
  });
  $('email-form').addEventListener('submit', (event) => { event.preventDefault(); run(withEmail); });
  $('code-form').addEventListener('submit', (event) => { event.preventDefault(); run(verify); });

  // Apple and Google come back here with the outcome after the #. Take it out of the address first.
  const back = new URLSearchParams(location.hash.slice(1));
  if (location.hash) history.replaceState(null, '', location.pathname);
  show('start');
  if (back.has('error')) notice('That sign-in did not work. Try again, or use another way.');
  else if (back.has('challenge_id')) {
    challenge = back.get('challenge_id');
    if (back.has('mailed')) askCode('That address already has an account, so we emailed you a code. Enter it here to join the two.');
    else run(() => finish(back.get('code') || ''));
  } else run(async () => { try { render(await send('GET', '')); } catch (error) { if (error.code !== 'invalid_session') throw error; } });
})();

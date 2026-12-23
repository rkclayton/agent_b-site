// Stand-in for the account server, for building and testing this page only.
// It follows account-v1: signatures, sequence numbers, code attempts and errors. Two things here
// are not on the real server yet: the device kind "web" and browser (CORS) access from agentb.app.
import http from 'node:http';
import crypto from 'node:crypto';
import {readFileSync, existsSync, statSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), site = path.join(here, '../../public');
const sha = (value) => crypto.createHash('sha256').update(value).digest();
const parts = (...values) => sha(values.join('\0'));
const TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2'};
export const CODE = '024680';

export async function start({pending = false, unset = []} = {}) {
  const challenges = new Map(), sessions = new Map(), seen = {deleted: false, refused: []};
  let origin;
  const check = (identity, digest, signature) => crypto.verify(null, digest,
    crypto.createPublicKey({key: {kty: 'OKP', crv: 'Ed25519', x: identity.ed25519_public}, format: 'jwk'}), Buffer.from(signature, 'base64url'));
  const refuse = (status, error) => { seen.refused.push(error); return [status, {error}]; };

  function answer(request, body) {
    const route = request.method + ' ' + request.url, input = body ? JSON.parse(body) : {};
    if (route === 'POST /v1/account/sign-in' || route === 'POST /v1/account/provider/start') {
      const {identity, kind, name, email, provider} = input;
      const id = sha(Buffer.concat([Buffer.from(identity.ed25519_public, 'base64url'), Buffer.from(identity.x25519_public, 'base64url')])).toString('hex').slice(0, 32);
      if (id !== identity.key_id || kind !== 'web' || !name) return refuse(400, 'invalid_payload');
      if (unset.includes(provider)) return refuse(503, 'not_configured');
      const challenge = crypto.randomBytes(16).toString('hex');
      challenges.set(challenge, {identity, name, kind, email, provider, tries: 0});
      const host = provider === 'apple' ? 'https://appleid.apple.com/auth/authorize' : 'https://accounts.google.com/o/oauth2/v2/auth';
      return [202, {challenge_id: challenge, expires_in_s: 600, ...provider && {nonce: 'n', web_client_id: 'stand-in', authorize_url: `${host}?state=${challenge}`}}];
    }
    if (route === 'POST /v1/account/verify') {
      const c = challenges.get(input.challenge_id);
      if (!c || ++c.tries > 5 || input.code !== CODE || !check(c.identity, parts('agentb/account-verify/v1', input.challenge_id, input.code, c.identity.key_id), input.signature)) return refuse(401, 'invalid_code');
      challenges.delete(input.challenge_id);
      const token = crypto.randomBytes(32).toString('base64url');
      sessions.set(token, {...c, last: 0, reads: 0});
      return [200, {token, expires_at: new Date(Date.now() + 2592e6), device_state: pending ? 'pending' : 'approved'}];
    }
    const token = (request.headers.authorization || '').replace('Bearer ', ''), s = sessions.get(token), n = request.headers['x-agentb-sequence'];
    if (!s || !(Number(n) > s.last) || !check(s.identity, parts('agentb/account-request/v1', token, n, request.method, request.url, sha(body).toString('hex')), request.headers['x-agentb-signature'])) return refuse(401, 'invalid_session');
    s.last = Number(n);
    if (route === 'GET /v1/account') {
      if (pending && ++s.reads < 2) return [200, {device_state: 'pending'}];
      return [200, {device_state: 'approved', email: s.email || 'someone@example.org', sign_in: s.provider ? ['email', s.provider] : ['email'], created_at: '2026-12-01T10:00:00Z', entitlement: {plan: 'free', unlocks: []}}];
    }
    if (route === 'GET /v1/account/devices') return [200, {devices: [
      {identity: {key_id: '1'.repeat(32)}, name: 'Studio-PC', kind: 'windows', approved_at: '2026-12-01T10:00:00Z', last_seen: '2026-12-22T18:00:00Z'},
      {identity: {key_id: '2'.repeat(32)}, name: 'Pocket <b>phone</b>', kind: 'android', last_seen: '2026-12-21T18:00:00Z'},
      {identity: s.identity, name: s.name, kind: s.kind, approved_at: new Date(), last_seen: new Date()}]}];
    if (route === 'DELETE /v1/account/session') { sessions.delete(token); return [200, {accepted: true}]; }
    if (route === 'DELETE /v1/account') { sessions.clear(); seen.deleted = true; return [200, {accepted: true, ...s.provider === 'apple' && {apple_revoked: false}}]; }
    return refuse(404, 'not_found');
  }
  const api = http.createServer((request, response) => {
    let body = '';
    request.on('data', (chunk) => { body += chunk; }).on('end', () => {
      const headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Methods': 'GET, POST, DELETE', 'Access-Control-Allow-Headers': 'authorization, content-type, x-agentb-sequence, x-agentb-signature', 'Content-Type': 'application/json'};
      if (request.method === 'OPTIONS') { response.writeHead(204, headers).end(); return; }
      const [status, value] = answer(request, body);
      response.writeHead(status, headers).end(JSON.stringify(value));
    });
  });
  const web = http.createServer((request, response) => {
    let name = decodeURIComponent(new URL(request.url, 'http://x').pathname);
    if (name.endsWith('/')) name += 'index.html';
    const root = name.startsWith('/account/') ? path.join(here, '..') : site, file = path.join(root, name);
    if (!file.startsWith(root) || !existsSync(file) || !statSync(file).isFile()) { response.writeHead(404).end(); return; }
    let data = readFileSync(file);
    const url = `http://127.0.0.1:${api.address().port}`;
    if (name === '/account/index.html') data = data.toString().replace('https://broker.agentb.app', url);
    response.writeHead(200, {'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Content-Security-Policy': `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src ${url}; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`}).end(data);
  });
  await new Promise((done) => api.listen(0, '127.0.0.1', done));
  await new Promise((done) => web.listen(0, '127.0.0.1', done));
  origin = `http://127.0.0.1:${web.address().port}`;
  return {url: origin + '/account/', seen, close: () => { api.close(); web.close(); api.closeAllConnections(); web.closeAllConnections(); }};
}
if (process.argv[1] === fileURLToPath(import.meta.url)) console.log('Open', (await start()).url, 'and use the code', CODE);

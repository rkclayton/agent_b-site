// Stand-in for the account server, for building and testing this page only.
// It follows "Sign in on the website" in the server's account-v1 document.
import http from 'node:http';
import crypto from 'node:crypto';
import {readFileSync, existsSync, statSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), site = path.join(here, '../../public');
const TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2'};
const HOSTS = {apple: 'https://appleid.apple.com/auth/authorize', google: 'https://accounts.google.com/o/oauth2/v2/auth'};
export const CODE = '024680', RETURN_CODE = 'provider-code';

export async function start({unset = [], stale = false} = {}) {
  const challenges = new Map(), sessions = new Map(), seen = {deleted: false, refused: []};
  let origin;
  const refuse = (status, error) => { seen.refused.push(error); return [status, {error}]; };

  function answer(request, body) {
    const route = request.method + ' ' + request.url, input = body ? JSON.parse(body) : {};
    if (request.headers.origin !== origin) return refuse(403, 'origin_refused');
    if (route === 'POST /v1/account/web/start') {
      const {method, email, verifier_hash: hash} = input;
      if (!/^[\w-]{43}$/.test(hash || '') || (method === 'email') !== Boolean(email)) return refuse(400, 'invalid_payload');
      if (unset.includes(method)) return refuse(503, 'not_configured');
      const id = crypto.randomBytes(16).toString('hex');
      challenges.set(id, {method, email, hash, tries: 0});
      return [202, {challenge_id: id, expires_in_s: 600, ...HOSTS[method] && {authorize_url: `${HOSTS[method]}?state=${id}`}}];
    }
    if (route === 'POST /v1/account/web/finish') {
      const c = challenges.get(input.challenge_id), hash = crypto.createHash('sha256').update(input.verifier || '').digest('base64url');
      if (!c || ++c.tries > 5 || ![CODE, RETURN_CODE].includes(input.code) || hash !== c.hash) return refuse(401, 'invalid_code');
      challenges.delete(input.challenge_id);
      const id = crypto.randomBytes(16).toString('hex');
      sessions.set(id, c);
      return [200, account(c), `account=${id}; HttpOnly; SameSite=Strict; Path=/v1/account/web`];
    }
    const id = /account=(\w+)/.exec(request.headers.cookie || '')?.[1], s = sessions.get(id);
    if (!s) return refuse(401, 'invalid_session');
    if (route === 'GET /v1/account/web') return [200, account(s)];
    if (route === 'DELETE /v1/account/web/session') { sessions.delete(id); return [200, {accepted: true}]; }
    if (route === 'DELETE /v1/account/web') {
      if (stale) return refuse(403, 'fresh_sign_in_required');
      sessions.clear(); seen.deleted = true;
      return [200, {accepted: true, ...s.method === 'apple' && {apple_revoked: false}}];
    }
    return refuse(404, 'not_found');
  }
  const account = (s) => ({email: s.email || 'someone@example.org', sign_in: s.method === 'email' ? ['email'] : ['email', s.method], created_at: '2026-12-01T10:00:00Z', entitlement: {plan: 'free', unlocks: []}, devices: [
    {name: 'Studio-PC', kind: 'windows', approved: true, last_seen: '2026-12-22T18:00:00Z'},
    {name: 'Pocket <b>phone</b>', kind: 'android', approved: false, last_seen: '2026-12-21T18:00:00Z'}]});
  const api = http.createServer((request, response) => {
    let body = '';
    request.on('data', (chunk) => { body += chunk; }).on('end', () => {
      const headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true', 'Access-Control-Allow-Methods': 'GET, POST, DELETE', 'Access-Control-Allow-Headers': 'content-type', 'Content-Type': 'application/json'};
      if (request.method === 'OPTIONS') { response.writeHead(204, headers).end(); return; }
      const [status, value, cookie] = answer(request, body);
      if (cookie) headers['Set-Cookie'] = cookie;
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

const http = require('http');
const match = require('@unblockneteasemusic/server');

const PORT = process.env.PORT || 4000;
// 跨平台音源优先级；qq 需 QQ_COOKIE，migu 需 MIGU_COOKIE，缺失会自动跳过
const DEFAULT_SOURCES = ['bilibili', 'kugou', 'kuwo', 'migu', 'qq'];

function send(res, obj) {
  res.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' });
  res.end(JSON.stringify(obj));
}

const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://localhost');
  if (u.pathname !== '/match') {
    res.writeHead(404);
    return res.end('not found');
  }
  const id = u.searchParams.get('id');
  if (!id) return send(res, { code: 400, url: null, msg: 'id required' });

  const source = u.searchParams.get('source')
    ? u.searchParams.get('source').split(',')
    : DEFAULT_SOURCES;

  try {
    const r = await match(id, source);
    console.log(`[OK] ${id} -> ${r.source} ${r.url}`);
    send(res, { code: 200, url: r.url, br: r.br, size: r.size, source: r.source });
  } catch (e) {
    const msg = (e && e.message) ? e.message : String(e);
    console.log(`[FAIL] ${id} -> ${msg}`);
    send(res, { code: 502, url: null, msg });
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`UNM match shim @ http://0.0.0.0:${PORT}`);
});

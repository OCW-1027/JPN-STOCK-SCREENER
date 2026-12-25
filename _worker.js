// 이 주소(stock-screener-ev3.pages.dev)는 그대로 두고, 화면은 GitHub Pages에서 가져와 보여 줍니다.
// 15분마다 화면이 바뀌어도 Cloudflare 빌드는 돌지 않습니다. 이 파일을 고칠 때만 빌드 1회.
const HOST = 'https://ocw-1027.github.io', BASE = '/JPN-STOCK-SCREENER';
const KEEP = ['content-type', 'etag', 'last-modified', 'accept-ranges', 'content-range'];

export default {
  async fetch(req) {
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405, headers: { allow: 'GET, HEAD' } });
    const u = new URL(req.url);
    const ask = new Headers();
    for (const k of ['accept', 'accept-language', 'if-none-match', 'if-modified-since', 'range']) { const v = req.headers.get(k); if (v) ask.set(k, v); }
    let r;
    try { r = await fetch(HOST + BASE + u.pathname + u.search, { method: req.method, headers: ask, redirect: 'manual' }); }
    catch (e) { return new Response('잠시 뒤 다시 열어 주세요. / しばらくしてからもう一度開いてください。', { status: 502, headers: { 'content-type': 'text/plain; charset=utf-8', 'retry-after': '60' } }); }
    const h = new Headers();
    for (const k of KEEP) { const v = r.headers.get(k); if (v) h.set(k, v); }
    h.set('x-content-type-options', 'nosniff');
    h.set('cache-control', 'public, max-age=0, must-revalidate');
    const to = r.headers.get('location');
    if (to) { // 폴더 주소의 「/」 붙이기 등 — GitHub 주소가 드러나지 않게 이 주소로 바꿈
      const t = new URL(to, HOST + BASE + u.pathname);
      if (t.hostname === 'ocw-1027.github.io' && t.pathname.startsWith(BASE + '/')) h.set('location', u.origin + t.pathname.slice(BASE.length) + t.search);
      else return new Response('Not Found', { status: 404 });
    }
    return new Response(r.body, { status: r.status, headers: h });
  }
};

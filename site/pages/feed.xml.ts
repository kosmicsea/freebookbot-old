import type { APIRoute } from 'astro';
import { books } from '../lib/books';

const BASE = 'https://kosmicsea.github.io/freebookbot';

export const GET: APIRoute = () => {
  const items = [...books]
    .sort((a, b) => (a.first_seen < b.first_seen ? 1 : -1))
    .slice(0, 50)
    .map(b => `    <item>
      <title>${escapeXml(b.title)}</title>
      <link>${BASE}/books/${b.slug}</link>
      <description>${escapeXml(b.description.slice(0, 300))}</description>
      <pubDate>${new Date(b.first_seen).toUTCString()}</pubDate>
    </item>`).join('\n');
  const xml = `<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel>
  <title>Free ebooks for self-sufficiency</title>
  <link>${BASE}</link>
  <description>Free public-domain and open-licensed books on homesteading and preparedness.</description>
${items}
</channel></rss>`;
  return new Response(xml, { headers: { 'Content-Type': 'application/xml' } });
};

function escapeXml(s: string) {
  return s.replace(/[<>&'"]/g, c => ({ '<':'&lt;','>':'&gt;','&':'&amp;','\'':'&apos;','"':'&quot;' }[c]!));
}

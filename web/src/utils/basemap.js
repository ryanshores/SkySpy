/** CARTO basemap URLs, using Django's runtime key or Vite for standalone builds. */
export function cartoTileUrl(style = 'dark_nolabels') {
  const runtimeKey = globalThis.document?.querySelector('meta[name="skyspy-carto-key"]')?.content;
  const key = runtimeKey?.trim() || (import.meta.env.VITE_CARTO_API_KEY || '').trim();
  const url = `https://{s}.basemaps.cartocdn.com/${style}/{z}/{x}/{y}{r}.png`;
  return key ? `${url}?key=${encodeURIComponent(key)}` : url;
}

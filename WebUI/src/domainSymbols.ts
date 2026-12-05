import ms from 'milsymbol';

// Unknown-identity surface group and fixed-wing aviation squadron.
const genericCode = { naval: '10013000001210000000', air: '10011000161208000000' };
const svgUrls = new Map<string, string | null>();

function renderCode(code: string, older: boolean): string | null {
  const key = older ? `${code}:older` : code;
  const cached = svgUrls.get(key);
  if (cached !== undefined) return cached;

  // Fade the fill without changing the SIDC's operational status.
  const symbol = new ms.Symbol(code, { size: 24, fillOpacity: older ? 0.25 : 1 });
  const url = symbol.isValid() === true
    ? `data:image/svg+xml,${encodeURIComponent(symbol.asSVG())}`
    : null;
  svgUrls.set(key, url);
  return url;
}

export function domainSymbolUrl(domain?: string, sidc?: string, older = false): string | null {
  if (domain !== 'naval' && domain !== 'air') return null;

  const code = sidc?.trim() ?? '';
  const symbolSet = code.slice(4, 6);
  const allowedSets = domain === 'naval' ? ['30', '35'] : ['01', '10'];
  if (/^\d{20}$/.test(code) && allowedSets.includes(symbolSet)) {
    const url = renderCode(code, older);
    if (url) return url;
  }
  return renderCode(genericCode[domain], older);
}

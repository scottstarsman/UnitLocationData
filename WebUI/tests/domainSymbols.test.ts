import { test } from 'node:test';
import assert from 'node:assert/strict';
import { domainSymbolUrl } from '../src/domainSymbols.ts';

test('renders distinct symbols for surface ships, submarines, air units, and aircraft', () => {
  const symbols = [
    domainSymbolUrl('naval', '10033000001202010000'),
    domainSymbolUrl('naval', '10063500001101000002'),
    domainSymbolUrl('air', '10031000161208000000'),
    domainSymbolUrl('air', '10030100001101010000'),
  ];
  for (const symbol of symbols) assert.match(symbol ?? '', /^data:image\/svg\+xml,/);
  assert.equal(new Set(symbols).size, symbols.length);
  assert.ok(!symbols.includes(domainSymbolUrl('naval')));
  assert.ok(!symbols.includes(domainSymbolUrl('air')));
});

test('uses a domain-specific fallback for missing or unsupported codes', () => {
  const ship = domainSymbolUrl('naval');
  const aviation = domainSymbolUrl('air');
  assert.match(ship ?? '', /^data:image\/svg\+xml,/);
  assert.match(aviation ?? '', /^data:image\/svg\+xml,/);
  assert.notEqual(ship, aviation);
  assert.equal(domainSymbolUrl('naval', '10033000009999990000'), ship);
  assert.equal(domainSymbolUrl('naval', '10031000161208000000'), ship);
  assert.equal(domainSymbolUrl('air', 'invalid'), aviation);
});

test('leaves ground and legacy claims on the existing marker path', () => {
  assert.equal(domainSymbolUrl('ground', '10031000211211000000'), null);
  assert.equal(domainSymbolUrl(), null);
});

test('older observations fade the symbol fill while preserving its frame and icon', () => {
  for (const [domain, code] of [['naval', '10033000001202010000'], ['air', undefined]] as const) {
    const svg = (older: boolean) => decodeURIComponent(domainSymbolUrl(domain, code, older) ?? '');
    const previous = svg(true);
    assert.match(previous, /fill-opacity="0\.25"/);
    const withoutFillOpacity = (image: string) => image.replace(/ fill-opacity="[^"]+"/g, '');
    assert.equal(withoutFillOpacity(previous), withoutFillOpacity(svg(false)));
  }
});

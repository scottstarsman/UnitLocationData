import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { claimBounds, initialMapBounds, operationView } from '../src/engine.ts';

const europe = { longitude: 0.1, latitude: 49.05, theater: 'western_europe' };
const norma = { longitude: -0.3, latitude: 49.3, theater: 'western_europe' };
const lunga = { longitude: 160.05, latitude: -9.43, theater: 'pacific' };
const tulagi = { longitude: 160.2, latitude: -9.1, theater: 'pacific' };

describe('claimBounds', () => {
  it('returns null when there are no coordinates', () => {
    assert.equal(claimBounds([]), null);
    assert.equal(claimBounds([{ longitude: Number.NaN, latitude: 0 }]), null);
  });
  it('covers every point', () => {
    assert.deepEqual(claimBounds([europe, norma]), [-0.3, 49.05, 0.1, 49.3]);
  });
});

describe('initialMapBounds', () => {
  const mixed = [europe, norma, lunga, tulagi];

  it('opens on western_europe when the filter is All theaters', () => {
    assert.deepEqual(initialMapBounds(mixed, ''), claimBounds([europe, norma]));
  });

  it('opens on the selected theater', () => {
    assert.deepEqual(initialMapBounds(mixed, 'pacific'), claimBounds([lunga, tulagi]));
  });

  it('does not use the global Europe-to-Pacific box', () => {
    const opening = initialMapBounds(mixed, '');
    const world = claimBounds(mixed);
    assert.ok(opening);
    assert.ok(world);
    assert.ok(opening[2] - opening[0] < 20, 'opening width should stay a campaign area');
    assert.ok(world[2] - world[0] > 100, 'the unfiltered box spans oceans');
  });

  it('falls back to the busiest theater when western_europe is absent', () => {
    const africa = [
      { longitude: 10, latitude: 36, theater: 'north_africa' },
      { longitude: 11, latitude: 35, theater: 'north_africa' },
      { longitude: 12, latitude: 32, theater: 'north_africa' },
      { longitude: 30, latitude: 55, theater: 'eastern_front' },
    ];
    assert.deepEqual(initialMapBounds(africa, ''), claimBounds(africa.slice(0, 3)));
  });

  it('returns the only available box when every claim is in one theater', () => {
    assert.deepEqual(initialMapBounds([lunga, tulagi], ''), claimBounds([lunga, tulagi]));
  });
});

describe('operationView', () => {
  const operations = [
    { operation_id: 'campaign', parent_operation_id: '', name: 'Campaign', depth: '0', operation_path: 'Campaign' },
    { operation_id: 'battle', parent_operation_id: 'campaign', name: 'Battle', depth: '1', operation_path: 'Campaign > Battle' },
    { operation_id: 'phase', parent_operation_id: 'battle', name: 'Phase', depth: '2', operation_path: 'Campaign > Battle > Phase' },
    { operation_id: 'empty', parent_operation_id: '', name: 'Empty', depth: '0', operation_path: 'Empty' },
  ];
  const claims = [
    { ...europe, operation_id: 'campaign', date: '1944-06-10' },
    { ...norma, operation_id: 'phase', date: '1944-06-06' },
    { ...lunga, operation_id: 'other', date: '1942-08-07' },
  ];

  it('fits the selected operation and all descendants, excluding unrelated points', () => {
    assert.deepEqual(operationView(claims, operations, 'campaign', '1944-06-08')?.bounds, claimBounds([europe, norma]));
    assert.deepEqual(operationView(claims, operations, 'battle', '1944-06-08')?.bounds, claimBounds([norma]));
  });

  it('keeps dates within the recorded range, including its endpoints', () => {
    for (const date of ['1944-06-06', '1944-06-08', '1944-06-10']) {
      assert.equal(operationView(claims, operations, 'campaign', date)?.date, date);
    }
  });

  it('jumps to the first mapped observation when the selected date is outside the range', () => {
    for (const date of ['1944-06-05', '1944-06-11']) {
      assert.equal(operationView(claims, operations, 'campaign', date)?.date, '1944-06-06');
    }
  });

  it('uses the first eligible date when other filters hide the opening observation', () => {
    const nonNaval = (claim: typeof claims[number]) => claim.operation_id !== 'phase';
    const view = operationView(claims, operations, 'campaign', '1944-06-01', nonNaval);
    assert.equal(view?.date, '1944-06-10');
    assert.deepEqual(view?.bounds, claimBounds([europe, norma]));
  });

  it('finds the first eligible date if an in-range day shows nothing', () => {
    assert.equal(operationView(claims, operations, 'campaign', '1944-06-08', () => true, false)?.date, '1944-06-06');
    assert.equal(operationView(claims, operations, 'campaign', '1944-06-08', () => false, false)?.date, '1944-06-08');
  });
  it('returns no map or date change for an empty operation or All operations', () => {
    assert.equal(operationView(claims, operations, 'empty', '1944-06-08'), null);
    assert.equal(operationView(claims, operations, '', '1944-06-08'), null);
  });
});

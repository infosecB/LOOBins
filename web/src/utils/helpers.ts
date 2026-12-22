const base = import.meta.env.BASE_URL.replace(/\/$/, '');

export function url(path: string): string {
  return `${base}${path}`;
}

// Link into the /binaries/ filter UI. Tactics are matched by slug, tags by exact value.
export function filterUrl(facet: 'tactic' | 'tag', value: string): string {
  const param = facet === 'tactic' ? slugify(value) : value;
  return url(`/binaries/?${new URLSearchParams({ [facet]: param })}`);
}

export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/(^-|-$)/g, '');
}

export function loobinTags(loobin: any): string[] {
  return [...new Set<string>(loobin.data.example_use_cases.flatMap((uc: any) => uc.tags ?? []))];
}

// Relative to build time; the site redeploys whenever a LOOBin is added.
const NEW_WINDOW_MS = 90 * 24 * 60 * 60 * 1000;

export function isNew(created: Date): boolean {
  return Date.now() - created.getTime() < NEW_WINDOW_MS;
}

export function formatDate(date: Date): string {
  return date.toISOString().split('T')[0];
}

// Tactics in ATT&CK kill-chain order.
export const tacticOrder = [
  'Reconnaissance',
  'Resource Development',
  'Initial Access',
  'Execution',
  'Persistence',
  'Privilege Escalation',
  'Stealth',
  'Defense Impairment',
  'Credential Access',
  'Discovery',
  'Lateral Movement',
  'Collection',
  'Exfiltration',
  'Command and Control',
  'Impact',
];

export function loobinTactics(loobin: any): string[] {
  const tactics = new Set<string>(loobin.data.example_use_cases.flatMap((uc: any) => uc.tactics ?? []));
  return tacticOrder.filter((t) => tactics.has(t));
}

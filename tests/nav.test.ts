import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

const header = readFileSync(new URL('../src/components/SiteHeader.astro', import.meta.url), 'utf8');

describe('station nav', () => {
  it('adds Cosmic Oddity and Calm after About, opening in a new tab', () => {
    const about = header.indexOf("label: 'About'");
    const cosmicOddity = header.indexOf("label: 'Cosmic Oddity'");
    const calm = header.indexOf("label: 'Calm (Invite Only)'");
    const schedule = header.indexOf("label: 'Schedule'");
    expect(about).toBeGreaterThan(-1);
    expect(cosmicOddity).toBeGreaterThan(about);
    expect(calm).toBeGreaterThan(cosmicOddity);
    expect(schedule).toBeGreaterThan(calm);
    expect(header).toContain("href: 'https://cosmicoddity.band'");
    expect(header).toContain("href: 'https://calm.badradio.rocks'");
    expect(header).toContain("target={'external' in link ? '_blank' : undefined}");
    expect(header).toContain("rel={'external' in link ? 'noopener' : undefined}");
  });

  it('keeps the same links on the desktop nav and the mobile menu', () => {
    expect(header).toContain('aria-controls="station-menu"');
    expect(header).toContain('data-nav-panel');
    expect(header.match(/label: 'Cosmic Oddity'/g)?.length).toBe(1);
    expect((header.match(/\{link\.label\}/g) ?? []).length).toBe(2);
  });
});

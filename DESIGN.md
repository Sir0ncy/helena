---
version: 4.0
name: helena-monochrome-liquid-glass
description: Monochrome dark Liquid Glass design system for Helena. Zero-saturation grayscale, deep #131313 canvas, translucent frosted glass surfaces with backdrop blur, and hairline alpha-white borders. Typography: Space Grotesk, Outfit, JetBrains Mono.

# Reference palette — concrete colors (zero-saturation monochrome)
palette:
  ref-black: "#0A0A0A"          # universal root canvas
  ref-surface: "#131313"        # base surface
  ref-surface-dim: "#131313"
  ref-surface-bright: "#3a3939"
  ref-surface-lowest: "#0e0e0e"
  ref-surface-low: "#1c1b1b"
  ref-surface-container: "#201f1f"
  ref-surface-container-high: "#2a2a2a"
  ref-surface-container-highest: "#353534"
  ref-on-surface: "#e5e2e1"     # primary text
  ref-on-surface-variant: "#c4c7c8"
  ref-inverse-surface: "#e5e2e1"
  ref-inverse-on-surface: "#313030"
  ref-outline: "#8e9192"
  ref-outline-variant: "#444748"
  ref-surface-tint: "#c6c6c6"
  ref-primary: "#ffffff"        # primary fills / CTAs
  ref-on-primary: "#2f3131"     # text on white fills
  ref-secondary: "#c7c6c6"      # body reading tone
  ref-tertiary: "#525252"      # metadata / inactive states
  ref-error: "#ffb4ab"         # only for KEV/critical severity
  ref-on-error: "#690005"
  ref-ambient-glow: "#333333"  # backlight orb source

# Semantic roles — map palette to meaning; components consume these
semantic:
  accent: "{palette.ref-primary}"         # primary CTAs / high-priority fills
  on-accent: "{palette.ref-on-primary}"   # text on white fills
  surface: "{palette.ref-surface}"
  surface-dim: "{palette.ref-surface-dim}"
  surface-bright: "{palette.ref-surface-bright}"
  surface-lowest: "{palette.ref-surface-lowest}"
  surface-low: "{palette.ref-surface-low}"
  surface-container: "{palette.ref-surface-container}"
  surface-container-high: "{palette.ref-surface-container-high}"
  surface-container-highest: "{palette.ref-surface-container-highest}"
  text-primary: "{palette.ref-on-surface}"
  text-secondary: "{palette.ref-secondary}"
  text-tertiary: "{palette.ref-tertiary}"
  text-muted: "{palette.ref-outline-variant}"
  critical: "{palette.ref-error}"         # CVSS 9.0+ / KEV

# Glass tokens — monochrome alpha-white layering over dark canvas
glass:
  fill: "rgba(255,255,255,0.04)"         # surface-glass
  fill-secondary: "rgba(255,255,255,0.05)" # surface-glass-secondary
  fill-hover: "rgba(255,255,255,0.08)"   # surface-glass-hover
  border-hairline: "rgba(255,255,255,0.05)"
  border-inset-top: "rgba(255,255,255,0.06)"
  border-subtle: "rgba(255,255,255,0.10)"
  border-accent: "rgba(255,255,255,0.20)"
  border-focus: "rgba(255,255,255,0.30)"
  shadow: "none"                          # no drop shadows; depth via glass layering
  blur-base: "blur(24px)"
  blur-navbar: "blur(32px)"
  transition-base: "220ms ease"

typography:
  font_family: "Space Grotesk, system-ui, -apple-system, sans-serif"
  font_mono: "JetBrains Mono, ui-monospace, monospace"
  font_body: "Outfit, system-ui, -apple-system, sans-serif"
  display-hero:
    fontFamily: "{typography.font_family}"
    fontSize: 48px
    fontWeight: 700
    lineHeight: 56px
    letterSpacing: -0.02em
  display-hero-mobile:
    fontFamily: "{typography.font_family}"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: "{typography.font_family}"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-lg-mobile:
    fontFamily: "{typography.font_family}"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-md:
    fontFamily: "{typography.font_family}"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: "{typography.font_family}"
    fontSize: 18px
    fontWeight: 500
    lineHeight: 26px
    letterSpacing: 0em
  body-default:
    fontFamily: "{typography.font_body}"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 25.6px
    letterSpacing: 0em
  body-sm:
    fontFamily: "{typography.font_body}"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22.4px
    letterSpacing: 0em
  label-action:
    fontFamily: "{typography.font_body}"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.01em
  label-badge:
    fontFamily: "{typography.font_body}"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.01em
  code-default:
    fontFamily: "{typography.font_mono}"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0em
  code-status:
    fontFamily: "{typography.font_mono}"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.02em
  code-micro:
    fontFamily: "{typography.font_mono}"
    fontSize: 11px
    fontWeight: 400
    lineHeight: 14px
    letterSpacing: 0.03em

rounded:
  sm: 0.25rem
  default: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px

spacing:
  gutter: 1.5rem
  gutter-mobile: 1rem
  margin: 2rem
  margin-mobile: 1rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem

components:
  brand-icon-lockup:
    iconSource: "helena.svg"
    iconSize: "28px x 28px"
    gap: 10px
    textColor: "{semantic.text-primary}"
    wordmarkSize: 16px
    wordmarkWeight: 600
    wordmarkTracking: 0.01em
    rounded: "{rounded.sm}"
  brand-icon-hero:
    iconSource: "helena.svg"
    iconSize: "56px x 56px"
    backgroundColor: "{glass.fill-secondary}"
    border: "1px solid {glass.border-hairline}"
    rounded: "{rounded.full}"
    padding: 10px
    backdropFilter: "{glass.blur-base}"
  brand-icon-avatar:
    iconSource: "helena.svg"
    iconSize: "24px x 24px"
    backgroundColor: "{glass.fill}"
    border: "1px solid {glass.border-hairline}"
    rounded: "{rounded.full}"
    padding: 4px
  floating-navbar:
    position: "sticky/fixed, floating above content"
    backgroundColor: "{glass.fill-secondary}"
    backdropFilter: "{glass.blur-navbar}"
    borderBottom: "1px solid {glass.border-hairline}"
    textColor: "{semantic.text-primary}"
    typography: "{typography.label-action}"
    height: 56px
    rounded: "{rounded.full}"
    padding: "0 16px"
    shadow: "{glass.shadow}"
  glass-card:
    backgroundColor: "{glass.fill}"
    backdropFilter: "{glass.blur-base}"
    border: "1px solid {glass.border-hairline}"
    borderTop: "1px solid {glass.border-inset-top}"
    textColor: "{semantic.text-primary}"
    rounded: "{rounded.xl}"
    padding: 24px
    minHeight: 160px
  kpi-stat-cell:
    backgroundColor: "{glass.fill}"
    backdropFilter: "{glass.blur-base}"
    border: "1px solid {glass.border-hairline}"
    borderTop: "1px solid {glass.border-inset-top}"
    textColor: "{semantic.text-primary}"
    numberTypography: "{typography.headline-md}"
    labelTypography: "{typography.label-badge}"
    rounded: "{rounded.xl}"
    padding: 20px 24px
  glass-button-primary:
    backgroundColor: "{semantic.accent}"
    textColor: "{semantic.on-accent}"
    typography: "{typography.label-action}"
    rounded: "{rounded.full}"
    padding: "12px 24px"
    height: 56px
    border: "none"
    hoverBackgroundColor: "{palette.ref-secondary}"
    activeScale: 1.02
  glass-button-secondary:
    backgroundColor: "{glass.fill-secondary}"
    backdropFilter: "{glass.blur-base}"
    border: "1px solid {glass.border-subtle}"
    textColor: "{semantic.text-primary}"
    typography: "{typography.label-action}"
    rounded: "{rounded.full}"
    padding: "10px 20px"
    height: 48px
    hoverBackgroundColor: "{glass.fill-hover}"
  chat-input-bar:
    position: "floating above page bottom/content"
    backgroundColor: "{glass.fill-secondary}"
    backdropFilter: "{glass.blur-navbar}"
    border: "1px solid {glass.border-hairline}"
    rounded: "{rounded.full}"
    padding: 8px
  chat-input:
    backgroundColor: "{glass.fill}"
    border: "1px solid {glass.border-subtle}"
    textColor: "{semantic.text-primary}"
    placeholderColor: "{semantic.text-muted}"
    typography: "{typography.label-action}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: 56px
  chat-send-button:
    backgroundColor: "{semantic.accent}"
    textColor: "{semantic.on-accent}"
    border: "none"
    rounded: "{rounded.full}"
    size: "56px x 56px"
  text-input:
    backgroundColor: "{glass.fill}"
    border: "1px solid {glass.border-subtle}"
    textColor: "{semantic.text-primary}"
    typography: "{typography.label-action}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: 56px
    focusBorderColor: "{glass.border-focus}"
  textarea-manifest:
    backgroundColor: "{glass.fill}"
    border: "1px solid {glass.border-subtle}"
    textColor: "{semantic.text-primary}"
    typography: "{typography.code-default}"
    rounded: "{rounded.md}"
    padding: 16px
  cve-feed-row:
    backgroundColor: "transparent"
    borderBottom: "1px solid {glass.border-hairline}"
    textColor: "{semantic.text-primary}"
    padding: 16px 8px
  badge-pill:
    backgroundColor: "{glass.fill-secondary}"
    border: "1px solid {glass.border-hairline}"
    textColor: "{semantic.text-primary}"
    typography: "{typography.label-badge}"
    rounded: "{rounded.full}"
    padding: "4px 12px"
  badge-critical:
    backgroundColor: "rgba(255, 180, 171, 0.10)"
    border: "1px solid rgba(255, 180, 171, 0.25)"
    textColor: "#ffb4ab"
  badge-primary:
    backgroundColor: "{glass.fill-secondary}"
    border: "1px solid {glass.border-subtle}"
    textColor: "{semantic.text-primary}"
  report-output-well:
    backgroundColor: "{glass.fill}"
    border: "1px solid {glass.border-hairline}"
    textColor: "{semantic.text-secondary}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.md}"
    padding: 16px

## Overview

Helena uses a minimal dark **Monochrome Liquid Glass** interface: zero-saturation grayscale, a deep #131313 canvas, translucent frosted glass surfaces, backdrop blur, and hairline alpha-white borders. Content stays primary; chrome recedes.

**Key traits**
- **Monochrome only:** Zero-saturation grayscale. Depth and hierarchy come from lightness and alpha-layering, not hue.
- **Floating glass:** Navbar and chat composer float above content with blur and translucency.
- **Accent white:** `{semantic.accent}` (`#FFFFFF`) for primary CTAs and filled controls; text `#0A0A0A` on white.
- **Minimal copy:** Short labels, single-line hero text, no long paragraphs.
- **Simple layout:** Generous whitespace, hairline boundaries, clear hierarchy.

## Brand Icon

Use the available icon asset: **`helena.svg`** (project root: `/home/sironcy/Documents/Code/PrakWeb/helena/helena.svg`).
- Serve/use it as the app icon (e.g. copy/export to `static/icon.svg` and reference via `url_for('static', filename='icon.svg')` in templates).
- Apply as favicon, navbar lockup, landing hero mark, and chatbot/assistant avatar per component tokens.
- Render with `object-fit: contain` (no cropping/distortion). Keep framing clean and readable on dark glass surfaces.
- Provide a simple inline SVG fallback if the asset fails to load.

## Colors

### Token graph (palette → semantic → component)
Concrete colors live only in `palette.*`. `semantic.*` roles map palette to meaning. Components reference semantic tokens, never raw literals, so the theme can be re-paired without rewriting components.

### Accent & Text
- **Accent white:** `{semantic.accent}` (`#FFFFFF`) — primary CTAs, filled controls, major headers. Text on accent: `{semantic.on-accent}` (`#0A0A0A`).
- **Text primary/secondary/tertiary/muted:** `{semantic.text-primary}` / `{semantic.text-secondary}` / `{semantic.text-tertiary}` / `{semantic.text-muted}`.

### Surfaces & Glass
- **Canvas:** `{semantic.surface}` base (`#131313`), `{semantic.surface-lowest}` (`#0e0e0e`), `{semantic.surface-bright}` (`#3a3939`) for panels.
- **Glass fills/borders:** `{glass.fill}`, `{glass.fill-secondary}`, `{glass.border-hairline}`, `{glass.border-subtle}`, `{glass.border-accent}`, `{glass.border-focus}`.
- **Depth:** `{glass.blur-base}` / `{glass.blur-navbar}` plus ambient glow layers. **No drop shadows** — depth via frosted glass, hairline highlights, and radial light fields.

### Semantic severity
- `semantic.critical` — CVSS 9.0+ / KEV active exploit (only hue in the system, kept minimal).

## Typography

Three typefaces, each with a defined role. Load via Google Fonts CDN in `templates/base.html`: Space Grotesk, Outfit, JetBrains Mono.

| Token | Use |
| :--- | :--- |
| `{typography.display-hero}` / `{typography.display-hero-mobile}` | Hero headline |
| `{typography.headline-lg}` / `{typography.headline-lg-mobile}` | Page/section titles |
| `{typography.headline-md}` / `{typography.headline-sm}` | Card and block titles |
| `{typography.body-default}` / `{typography.body-sm}` | UI and report text |
| `{typography.code-default}` / `{typography.code-status}` / `{typography.code-micro}` | CVE IDs, manifests, commands, telemetry |
| `{typography.label-action}` / `{typography.label-badge}` | Small labels, badges, buttons |
| Headers use snug vertical bounds and `-0.02em` tracking; body uses `1.6` line-height ratio.

## Liquid Glass & Components

### Material
- Use `backdrop-filter: {glass.blur-base}` (or navbar variant) on floating/translucent surfaces.
- Pair blur with semi-transparent monochrome fills and hairline alpha-white borders (`{glass.border-hairline}`).
- Add a `1px` top inset edge (`{glass.border-inset-top}`) for edge illumination on cards; keep shadows off.

### Floating Navbar
- Use `{components.floating-navbar}`: glass, `backdrop-filter: blur(32px)`, pill-shaped, hairline bottom border, floating/sticky above content.
- Contents: brand lockup (`helena.svg` + "HELENA"), minimal nav links, compact status items. Keep it uncluttered.

### Chatbot Input & Button
- Use `{components.chat-input-bar}` as a floating glass composer at the bottom of the chat area.
- Inside: `{components.chat-input}` (monochrome glass) + `{components.chat-send-button}` (white fill, black text, pill).
- Keep placeholder/helper text short (single line).

### Buttons & Inputs
- Primary actions: `{components.glass-button-primary}` (white fill `#FFFFFF`, black text, pill-shaped, `12px 24px`).
- Secondary/ghost actions: `{components.glass-button-secondary}` (translucent glass, hairline border).
- Inputs/textareas: glass surfaces, `16px` radius, `56px` height, focus border `{glass.border-focus}`; no colored glow.

### Cards & Data
- KPI/panels/feed containers use glass cards with `24px` radius, hairline borders, top inset edge highlight.
- Use monospace for technical identifiers/commands; keep rows compact and scannable.

## Layout & Content

- **Container:** max width `1280px` centered, `24px` (`1.5rem`) gutters, `32px` (`2rem`) margins desktop.
- **Spacing:** use the spacing scale (`{spacing.*}`) consistently; 8-point baseline grid.
- **Landing hero:** icon + short headline + one short supporting line (max) + one primary CTA. No multi-paragraph blocks.
- **General:** prioritize clarity and whitespace; remove non-essential decoration and copy.

## Do's and Don'ts

### Do
- Use `helena.svg` for brand iconography (favicon, navbar, hero, assistant avatar).
- Keep surfaces translucent with blur for navbar, chat composer, and floating panels.
- Use `{semantic.accent}` white sparingly for actions; keep the rest neutral off-white/gray on dark.
- Keep text minimal and direct; favor single-line supporting copy.
- Ensure 44px minimum tap targets for interactive controls.
- Use zero-saturation only; no chromatic accent colors except critical severity.

### Don't
- Don't add long landing-page paragraphs or dense marketing copy.
- Don't use heavy opaque blocks where glass layering fits (navbar/chat composer should feel floating).
- Don't introduce chromatic accent colors (blue/red/green) outside critical severity state.
- Don't use drop shadows (`box-shadow`) — depth via glass layering and hairline boundaries only.
- Don't crop or distort `helena.svg`; keep it contained and legible.
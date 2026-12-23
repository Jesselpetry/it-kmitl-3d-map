# IT KMITL 3D Map — Web Design System

Aligned with `/Users/chatan/Desktop/Keep/design-guides` (`P0-CORE`, `guide-01`, `guide-02`, `guide-04`, `guide-06`, `guide-16`, `templates/nextjs-shadcn`, `templates/tailwindcss`).

## 1. Layered Design Tokens (`src/app/globals.css`)

- **Layer 1 — Primitives (`oklch()`):** `--neutral-*`, `--brand-*` (matched to official IT KMITL `#2255A4`), `--success-*`, `--danger-*`. Never referenced directly in components.
- **Layer 2 — Semantic Tokens (`@theme inline`):**
  - Surfaces: `bg-background`, `bg-surface`, `bg-surface-subtle`, `bg-surface-hover`
  - Text: `text-foreground`, `text-foreground-secondary`, `text-muted-foreground` (contrast >= 4.5:1 on white)
  - Borders: `border-border`, `border-border-subtle`, `border-border-strong`
  - Actions: `bg-primary`, `hover:bg-primary-hover`, `text-primary-foreground`, `bg-accent`, `border-accent-border`, `text-accent-foreground`
  - Radius: unified `--radius: 0.75rem` (`rounded-xl` for panels, `rounded-lg` for controls)
  - Elevation (Restrained Semi-Flat):
    - `shadow-panel`: `0 1px 2px oklch(0.2 0.02 255 / 0.06)` — hairline cue only; no heavy drop shadows on floating HUD panels, buttons, or pins.
    - `shadow-overlay`: `0 8px 24px oklch(0.2 0.02 255 / 0.10)` — reserved strictly for modal `Dialog` and mobile `Sheet`.

## 2. Unified Panel Standard (`src/components/ui/panel.tsx`)

All 4 floating HUD regions share the exact same container, viewport padding (`12px` mobile / `16px` desktop), radius (`rounded-xl`), border (`border-border`), and surface (`bg-surface/95 backdrop-blur-sm shadow-panel`):

| Panel | Position | Structure |
| :--- | :--- | :--- |
| **Left Side Panel** (`MapSidebar.tsx`) | `left-3/4 inset-y-3/4`, `w-80` | `PanelHeader` (Official IT KMITL SVG Logo, no decorative badge) → `PanelSection` (Search input) → `<nav>` categorized list → `PanelFooter` (Credits trigger) |
| **Top-Right Panel** (`TopControls.tsx`) | `top-3/4 right-3/4`, `h-10` | Single unified `Panel` toolbar: Mode Switcher \| `Separator` \| Time-of-Day Switcher \| `Separator` \| Utility Actions |
| **Bottom-Right Panel** (`LocationCard.tsx`) | `bottom-3/4 right-3/4`, `w-80` | `PanelHeader` (Title + Category/EN subtitle + collapse) → `PanelSection` (Description) → `PanelFooter` (Single Primary CTA: "ลงไปเดินตรงนี้") |
| **Bottom-Center Walk Panel** (`WalkHud.tsx`) | `bottom-3/4 inset-x-0` | Single `Panel` status bar with `kbd` hints + outline exit button |

## 3. Typography & Accessibility Rules

- **Fonts (`src/app/layout.tsx`):** `Plus Jakarta Sans` (Latin) paired with `Kanit` (Thai), loaded with only 3 weights (`400, 500, 600`).
- **Thai Safety (`guide-04`):** No `tracking-*` on Thai text; explicit `leading-snug` / `leading-normal` / `leading-relaxed` to prevent vowel and tone mark clipping (`ปี่ ญู ฐู น้ำ ที่นี่ กตัญญู`).
- **A11y (`guide-06`, `guide-14`):** Single primary button per view, `aria-pressed` on toggle groups, `aria-current="location"` on active sidebar item, `role="status"` on loading & copy confirmations, visible `focus-visible:ring-2`, and `motion-reduce:transition-none`.

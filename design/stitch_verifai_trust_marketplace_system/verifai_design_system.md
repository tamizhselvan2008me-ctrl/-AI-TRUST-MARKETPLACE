---
name: "VERIFAI — AI Trust Marketplace"
description: "An authoritative, security-first e-commerce design system built around Deep Navy, Premium Blue, and transparent AI verification evidence."
---

## Overview

VERIFAI is an AI-powered trust marketplace ("Shop Smart. Verify First. Buy with Trust.") uniting an AI product authentication platform, a multi-vendor marketplace of approved sellers, and an English/Tamil shopping assistant.

The visual language balances **Corporate / Modern** authority with **Minimalism**: crisp pure-white and cool-gray surfaces anchored by Deep Navy (`#101C35`), confident Premium Blue (`#2563EB`) interactive actions, and restrained Electric Blue (`#38BDF8`) intelligence accents. Every verification state pairs color with an explicit icon, label, evidence summary, and timestamp—never making unsubstantiated authenticity claims.

## Colors

All user-specified brand and status colors are preserved verbatim. Surfaces default to light mode (`#FFFFFF` and `#F5F7FB`), with Deep Navy (`#101C35`) reserved for high-authority headers, trust banners, and dark-surface brand marks.

```yaml
colors:
  deep-navy: "#101C35"
  on-deep-navy: "#FFFFFF"
  premium-blue: "#2563EB"
  on-premium-blue: "#FFFFFF"
  electric-blue: "#38BDF8"
  on-electric-blue: "#101C35"

  verified: "#16A34A"
  verified-container: "#E8F8EE"
  on-verified-container: "#005320"

  suspicious: "#F59E0B"
  suspicious-container: "#FFEEDE"
  on-suspicious-container: "#653E00"

  unverified: "#64748B"
  unverified-container: "#F0F0F8"
  on-unverified-container: "#3B4662"

  error: "#DC2626"
  on-error: "#FFFFFF"
  error-container: "#FFEDEA"
  on-error-container: "#93000A"

  light:
    primary: "#101C35"
    on-primary: "#FFFFFF"
    primary-container: "#D9E2FF"
    on-primary-container: "#0F1B34"
    secondary: "#2563EB"
    on-secondary: "#FFFFFF"
    secondary-container: "#EEF0FF"
    on-secondary-container: "#002A78"
    tertiary: "#38BDF8"
    on-tertiary: "#101C35"
    tertiary-container: "#E3F3FF"
    on-tertiary-container: "#00354A"
    surface: "#FFFFFF"
    surface-subtle: "#F5F7FB"
    surface-container: "#F0F0F8"
    on-surface: "#111827"
    on-surface-secondary: "#475569"
    outline: "#CBD5E1"
    outline-variant: "#E2E8F0"

  dark:
    primary: "#38BDF8"
    on-primary: "#101C35"
    primary-container: "#25304A"
    on-primary-container: "#D9E2FF"
    secondary: "#618BFF"
    on-secondary: "#00174B"
    surface: "#101C35"
    surface-subtle: "#0F1B34"
    surface-container: "#25304A"
    on-surface: "#FFFFFF"
    on-surface-secondary: "#BBC6E7"
    outline: "#3B4662"
    outline-variant: "#25304A"
```

## Typography

VERIFAI pairs **Poppins** for authoritative display and section headings, **Manrope** for UI titles, card headers, and button labels, and **Inter** for high-legibility body copy, specifications, and tabular metrics. Every display/headline level above `32px` includes a `-mobile` counterpart.

```yaml
typography:
  display-lg:
    fontFamily: "Poppins"
    fontSize: 48px
    fontWeight: 700
    lineHeight: 56px
    letterSpacing: -0.75px
  display-lg-mobile:
    fontFamily: "Poppins"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Poppins"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  headline-lg-mobile:
    fontFamily: "Poppins"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Poppins"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-sm:
    fontFamily: "Manrope"
    fontSize: 22px
    fontWeight: 700
    lineHeight: 28px
    letterSpacing: -0.1px
  title-lg:
    fontFamily: "Manrope"
    fontSize: 18px
    fontWeight: 700
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Manrope"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Manrope"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.3px
```

## Layout & Spacing

Desktop screens use a **Fixed-Max-Width 12-Column Grid** (`max-w-7xl`, `1280px`) with `24px` gutters and `24px` horizontal page margins. Mobile and Android-first screens use a **Fluid Grid** from `360px` to `430px` with `16px` page margins and `12px`–`16px` gutters. All spacing values derive from an `8px` base unit (with a `4px` half-step).

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section-sm: 40px
  section-lg: 64px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **tonal surface contrast** (`#FFFFFF` cards on `#F5F7FB` page grounds) paired with **crisp 1px outlines** (`outline-variant` `#E2E8F0`). Interactive cards use subtle navy-tinted ambient shadows on hover (`0 10px 25px -5px rgba(16, 28, 53, 0.08)`). Avoid heavy drop shadows, glassmorphism blur, and decorative gradients.

## Shapes

Corners are clean, modern, and technical: sharp enough to convey security and precision, rounded enough for approachable consumer shopping.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Motion is crisp, purposeful, and restrained. Interactive state changes (buttons, badges, card borders) respond in `120ms`. Drawer, modal, and verification scan transitions enter in `240ms` with smooth deceleration. Honor `prefers-reduced-motion` and animate only `transform`, `opacity`, and color properties.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Authoritative, transparent, and reassuring—never hyperbolic. State what was checked and what evidence supports a status.
- **Capitalisation:** Title Case for primary navigation, headings, and primary CTAs; Sentence case for descriptions, evidence summaries, and helper text.
- **Trust terminology:** Use **Verified** (trusted manufacturer/brand evidence confirmed), **Suspicious** (one or more risk indicators detected), and **Unverified** (insufficient trusted evidence—not a finding that a product is counterfeit). Never display "100% Authentic Guaranteed" without supporting evidence.
- **Demo data:** Clearly label sample catalog items and metrics as demo content where appropriate.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Searchbar** → `@components/searchbar.html` — `searchbar-standard`, `searchbar-with-suggestions`

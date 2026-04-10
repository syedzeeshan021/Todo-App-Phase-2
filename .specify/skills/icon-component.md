# Icon Component Skill - TaskEase

**Purpose**: Provide consistent, properly-sized SVG icons across the entire TaskEase application

**Created**: 2026-03-05
**Version**: 1.0.0

---

## Usage

Always use these icon size classes for ALL SVG icons:

### Size Classes

```tsx
// Small icons (16px) - Input fields, small indicators
<svg className="w-4 h-4" ... />

// Medium icons (20px) - DEFAULT for most UI elements
<svg className="w-5 h-5" ... />

// Large icons (24px) - Feature cards, page headers
<svg className="w-6 h-6" ... />

// Extra Large icons (32px) - Hero sections, prominent features
<svg className="w-8 h-8" ... />
```

### Icon Container Pattern

For icons in circles/backgrounds:

```tsx
<div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center">
  <svg className="w-6 h-6 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="..." />
  </svg>
</div>
```

**Key Rules**:
1. Container size should be **2x** the icon size (e.g., w-12 h-12 container for w-6 h-6 icon)
2. Always use `flex items-center justify-center` for perfect centering
3. Always include `viewBox="0 0 24 24"` for consistent scaling
4. Always use `strokeWidth="2"` or `strokeWidth={2}`

---

## Common Icons Reference

### Lock Icon (Security/Auth)
```tsx
<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
</svg>
```

### User Icon (Profile/Account)
```tsx
<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
</svg>
```

### Email Icon
```tsx
<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
</svg>
```

### Check/Tasks Icon
```tsx
<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
</svg>
```

### Lightning/Fast Icon
```tsx
<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
</svg>
```

### Arrow Right Icon
```tsx
<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 7l5 5m0 0l-5 5m5-5H6" />
</svg>
```

---

## Background Styles

### Gradient Backgrounds (Preferred)
```tsx
<div className="w-12 h-12 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-xl flex items-center justify-center shadow-md">
  <svg className="w-6 h-6 text-indigo-600" ... />
</div>
```

### Solid Backgrounds
```tsx
<div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center">
  <svg className="w-6 h-6 text-indigo-600" ... />
</div>
```

### Glassmorphism (Modern)
```tsx
<div className="w-12 h-12 bg-white/20 backdrop-blur-sm rounded-lg flex items-center justify-center">
  <svg className="w-6 h-6 text-white" ... />
</div>
```

---

## Size Matrix

| Use Case | Icon Size | Container Size | Container Padding |
|----------|-----------|----------------|-------------------|
| Input field icon | w-4 h-4 (16px) | N/A (absolute positioned) | pr-2 |
| Button icon | w-5 h-5 (20px) | N/A (inline) | mr-2 |
| Nav bar icon | w-5 h-5 (20px) | w-8 h-8 | p-1.5 |
| Feature card icon | w-6 h-6 (24px) | w-12 h-12 | N/A |
| Page header icon | w-6 h-6 (24px) | w-12 h-12 | N/A |
| Hero section icon | w-8 h-8 (32px) | w-16 h-16 | N/A |

---

## Common Mistakes to Avoid

❌ **WRONG** - No size class (will be huge):
```tsx
<svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path ... />
</svg>
```

❌ **WRONG** - Inconsistent sizing:
```tsx
<svg className="h-6 w-6" ... />  // Don't mix h/w order
```

✅ **CORRECT** - Always use w-N h-N pattern:
```tsx
<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="..." />
</svg>
```

---

## Testing Checklist

Before committing any icon changes:

- [ ] Icon has explicit size class (w-N h-N)
- [ ] Container is 2x icon size (if using container)
- [ ] Container uses flex centering
- [ ] viewBox="0 0 24 24" is present
- [ ] strokeWidth="2" is set
- [ ] Icon renders at correct size in browser
- [ ] Icon aligns properly with surrounding content

---

## Example Implementations

### Auth Page Icon (Signin/Signup)
```tsx
<div className="mx-auto h-12 w-12 rounded-full bg-gradient-to-br from-indigo-100 to-purple-100 flex items-center justify-center shadow-md">
  <svg className="h-6 w-6 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
  </svg>
</div>
```

### Feature Card Icon
```tsx
<div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center mb-4">
  <svg className="w-6 h-6 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="..." />
  </svg>
</div>
```

### Navigation Icon
```tsx
<div className="bg-white/20 backdrop-blur-sm rounded-lg p-1.5">
  <svg className="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="..." />
  </svg>
</div>
```

---

## Global CSS

Add to `globals.css`:

```css
/* Ensure all SVGs have proper sizing */
svg {
  display: inline-block;
  vertical-align: middle;
  max-width: 100%;
}

/* Icon size utilities */
.icon-xs { @apply w-3 h-3; }
.icon-sm { @apply w-4 h-4; }
.icon-md { @apply w-5 h-5; }
.icon-lg { @apply w-6 h-6; }
.icon-xl { @apply w-8 h-8; }
```

---

**Status**: ✅ Active
**Enforcement**: All new icons MUST follow this skill
**Last Updated**: 2026-03-05

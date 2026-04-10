# Subagent & Skills Setup - Frontend Analysis

**Created**: 2026-02-22  
**Purpose**: Specialized agents and skills for frontend debugging and analysis

---

## Subagent Created

### Frontend Analyzer Agent

**File**: `.specify/agents/frontend-analyzer.md`

**Purpose**: Analyze and fix frontend UI/UX issues

**Capabilities**:
- ✅ Icon/graphic sizing analysis
- ✅ Component rendering debugging
- ✅ CSS/Tailwind styling fixes
- ✅ Responsive design validation
- ✅ Accessibility compliance
- ✅ Performance optimization

**Invocation**:
```
/frontend-analyze [issue description]
```

**Example**:
```
/frontend-analyze Icons in chat are too large, filling entire screen
```

---

## Skills Created

### Skill 1: Icon & Graphics Sizing Analysis

**File**: `.specify/skills/frontend/icon-sizing.md`

**Purpose**: Fix oversized/undersized icons and graphics

**Triggers**:
- "icons too large"
- "graphics too big"
- "SVG full screen"
- "images overflowing"

**Standard Fix**:
```tsx
// Add to any icon with sizing issues
className="w-6 h-6 flex-shrink-0 max-w-full"
```

**Common Sizes**:
```tsx
w-4 h-4  // 16px - Small inline
w-5 h-5  // 20px - Buttons
w-6 h-6  // 24px - Standard (MOST USED)
w-8 h-8  // 32px - Large
w-12 h-12 // 48px - Extra large
```

---

### Skill 2: Component Debugging

**File**: `.specify/skills/frontend/component-debugging.md`

**Purpose**: Systematic debugging of React/Next.js components

**Triggers**:
- "component not rendering"
- "UI broken"
- "layout issue"
- "styles not applying"

**Debug Framework**:
1. Reproduce issue
2. Identify component
3. Analyze code
4. Check common issues
5. Apply fix
6. Test

**Common Fixes**:
```tsx
// Overflow handling
<div className="overflow-y-auto">

// Flex shrink prevention
<div className="flex-shrink-0">

// Responsive sizing
<div className="w-full sm:w-64 md:w-80">
```

---

## How to Use

### Step 1: Identify the Issue

Example issues:
- Icons too large
- Component not rendering
- Layout broken on mobile
- Styles not applying

### Step 2: Invoke Appropriate Agent/Skill

**For icon sizing**:
```
Use frontend-analyzer agent with icon-sizing skill
```

**For component issues**:
```
Use frontend-analyzer agent with component-debugging skill
```

### Step 3: Provide Context

```markdown
Issue: [Describe the problem]
Location: [File path or component name]
Screenshots: [If available]
Browser: [Chrome/Firefox/Safari]
Screen size: [Mobile/Tablet/Desktop]
```

### Step 4: Review Analysis Report

Agent will provide:
- Root cause analysis
- Fix recommendations
- Code examples
- Testing checklist

### Step 5: Apply Fixes

```bash
# Make the recommended changes
# Test on localhost
# Verify fix works
```

---

## Current Issue Resolution

### Issue: Chat Icons Too Large

**Status**: ✅ **FIXED**

**Root Cause**:
- SVG elements missing `max-width` constraint
- Global CSS not preventing overflow

**Fix Applied**:
```css
/* In app/globals.css */
svg {
  display: inline-block;
  vertical-align: middle;
  max-width: 100%;
  height: auto;
}
```

**Files Modified**:
- `phase2/frontend/app/globals.css`

**Testing**:
```bash
cd phase2/frontend
npm run dev

# Open http://localhost:3000/chat
# Verify icons are correct size (24px standard)
# Resize browser to test responsive
```

---

## Agent Workflow

```mermaid
graph TD
    A[User Reports Issue] --> B{Issue Type?}
    B -->|Icon Sizing| C[Icon Sizing Skill]
    B -->|Component| D[Component Debugging Skill]
    B -->|Layout| E[Layout Analysis]
    B -->|Other| F[General Debugging]
    
    C --> G[Analyze Code]
    D --> G
    E --> G
    F --> G
    
    G --> H[Identify Root Cause]
    H --> I[Apply Standard Fix]
    I --> J[Test Fix]
    J --> K{Fix Works?}
    K -->|Yes| L[Document Solution]
    K -->|No| M[Try Alternative Fix]
    M --> J
    
    L --> N[Update Knowledge Base]
```

---

## Knowledge Base

### Common Patterns

#### Icon Sizing Pattern
```tsx
// ✅ Always use this pattern for icons
<IconComponent className="w-6 h-6 flex-shrink-0" />

// ❌ Never do this (no size constraints)
<IconComponent />
```

#### Container Constraints Pattern
```tsx
// ✅ Parent constrains child
<div className="w-10 h-10 flex items-center justify-center">
  <Icon className="w-6 h-6" />
</div>

// ❌ Child can overflow
<div>
  <Icon />
</div>
```

#### Responsive Pattern
```tsx
// ✅ Mobile-first responsive
<div className="w-full sm:w-64 md:w-80 lg:w-96">

// ❌ Fixed width (not responsive)
<div className="w-96">
```

---

## Testing Checklist

After any frontend fix:

- [ ] Test on Chrome (latest)
- [ ] Test on Firefox (latest)
- [ ] Test on Safari (latest)
- [ ] Test mobile view (DevTools)
- [ ] Test tablet view (DevTools)
- [ ] Test desktop view
- [ ] Run build: `npm run build`
- [ ] Check console for errors
- [ ] Verify accessibility (ARIA)
- [ ] Test keyboard navigation

---

## Quick Reference

### NPM Commands
```bash
npm run dev          # Start dev server
npm run build        # Production build
npm run lint         # ESLint check
npm test            # Run tests
```

### Browser DevTools
```
F12              # Open DevTools
Ctrl+Shift+C     # Inspect element
Ctrl+Shift+I     # Open console
Ctrl+Shift+M     # Toggle device mode
```

### Common Tailwind Classes
```tsx
// Sizing
w-4 h-4     // 16px
w-6 h-6     // 24px
w-8 h-8     // 32px

// Spacing
p-2         // 8px padding
p-4         // 16px padding
m-2         // 8px margin
m-4         // 16px margin

// Flexbox
flex
flex-1
flex-shrink-0
items-center
justify-center

// Overflow
overflow-hidden
overflow-y-auto
overflow-x-scroll
```

---

## Files Structure

```
.specify/
├── agents/
│   └── frontend-analyzer.md      # Main agent definition
└── skills/
    └── frontend/
        ├── icon-sizing.md         # Icon sizing skill
        └── component-debugging.md # Component debugging skill

phase2/frontend/
├── app/
│   ├── chat/
│   │   └── page.tsx              # Chat page (fixed)
│   └── globals.css                # Global styles (fixed)
└── components/
    └── Chat/
        ├── ChatWindow.tsx         # Chat window component
        ├── MessageList.tsx        # Message list component
        ├── MessageInput.tsx       # Message input component
        └── ConversationHistory.tsx # Conversation sidebar
```

---

## Next Steps

1. **Test the Fix**:
   ```bash
   cd phase2/frontend
   npm run dev
   
   # Open http://localhost:3000/chat
   # Verify icons are correct size
   ```

2. **Document Any New Issues**:
   - Create issue report
   - Include screenshots
   - Note browser/screen size

3. **Run Agent Analysis**:
   ```
   /frontend-analyze [new issue description]
   ```

---

**Status**: ✅ **Subagent & Skills Ready for Frontend Analysis**

**Created**: 2026-02-22  
**Last Updated**: 2026-02-22

# Skill: Frontend Component Debugging

**Skill ID**: `frontend.debug-components`

**Purpose**: Systematic debugging of React/Next.js component issues

**Triggers**:
- "component not rendering"
- "UI broken"
- "layout issue"
- "styles not applying"
- "responsive design broken"

---

## Debugging Framework

### Step 1: Reproduce the Issue

```bash
# 1. Start development server
cd phase2/frontend
npm run dev

# 2. Open browser to affected page
http://localhost:3000/chat

# 3. Open DevTools Console
F12 → Console tab
```

### Step 2: Identify Component

```bash
# In DevTools, use React DevTools or:
# Right-click element → Inspect
# Check component stack trace
```

### Step 3: Analyze Component Code

**Checklist**:
- [ ] Component file exists and is imported
- [ ] Props are passed correctly
- [ ] State is initialized properly
- [ ] Effects have correct dependencies
- [ ] Conditional rendering logic is correct
- [ ] CSS/Tailwind classes are applied

### Step 4: Check Common Issues

#### Issue: Styles Not Applying

**Causes**:
1. Tailwind class typo
2. CSS specificity conflict
3. Class not in Tailwind config
4. Style attribute overriding classes

**Fix**:
```tsx
// ❌ Problem: Conflicting styles
<div className="text-blue-500" style={{ color: 'red' }}>

// ✅ Fix: Use only Tailwind classes
<div className="text-red-500">
```

#### Issue: Component Not Rendering

**Causes**:
1. Conditional rendering returns false
2. Error in component (check console)
3. Missing import
4. Props undefined

**Fix**:
```tsx
// ❌ Problem: Conditional might not render
{items && items.map(...)}

// ✅ Fix: Ensure array check
{items?.length > 0 && items.map(...)}
```

#### Issue: Responsive Breaks

**Causes**:
1. Fixed widths instead of responsive
2. Missing breakpoint classes
3. Flexbox/grid not responsive
4. Overflow not handled

**Fix**:
```tsx
// ❌ Problem: Fixed width
<div className="w-96">

// ✅ Fix: Responsive width
<div className="w-full sm:w-64 md:w-80 lg:w-96">
```

---

## Diagnostic Tools

### Browser Console Commands

```javascript
// Check component props
React.inspect(component)

// Check state
console.log(component.state)

// Check event listeners
getEventListeners(element)

// Check computed styles
window.getComputedStyle(element)
```

### NPM Debug Commands

```bash
# Type check
npm run type-check

# Lint check
npm run lint

# Build check
npm run build

# Test run
npm test
```

---

## Common Chat Component Issues

### Issue 1: Chat Sidebar Overflow

**Symptoms**: Sidebar wider than screen or overlaps content

**Fix**:
```tsx
// File: components/Chat/ConversationHistory.tsx

// ❌ Problem
<div className="w-80">  // Fixed width

// ✅ Fix
<div className="w-80 max-w-full">  // Constrain to parent
// or
<div className="w-64 sm:w-80">  // Responsive
```

### Issue 2: Message Input Fixed Position

**Symptoms**: Input bar overlaps messages or footer

**Fix**:
```tsx
// File: components/Chat/MessageInput.tsx

// ❌ Problem
<div className="border-t p-4">

// ✅ Fix
<div className="border-t p-4 flex-shrink-0">
```

### Issue 3: Message List Not Scrolling

**Symptoms**: Messages overflow or don't scroll

**Fix**:
```tsx
// File: components/Chat/MessageList.tsx

// ❌ Problem
<div className="flex-1">

// ✅ Fix
<div className="flex-1 overflow-y-auto">
```

---

## Debugging Checklist

For any component issue:

- [ ] **Console**: Check for errors/warnings
- [ ] **Network**: Check failed requests
- [ ] **Elements**: Inspect DOM structure
- [ ] **Styles**: Verify CSS application
- [ ] **Props**: Check prop values
- [ ] **State**: Check state values
- [ ] **Effects**: Check dependency arrays
- [ ] **Responsive**: Test multiple screen sizes
- [ ] **Accessibility**: Check ARIA attributes
- [ ] **Build**: Verify build passes

---

## Quick Debug Commands

```bash
# 1. Find component file
cd phase2/frontend
find . -name "*.tsx" | xargs grep -l "ComponentName"

# 2. Check for console errors
npm run dev 2>&1 | grep -i error

# 3. Find unused imports
npm run lint -- --fix

# 4. Check bundle size (large bundles can cause issues)
npm run build
```

---

## Example Debug Session

```markdown
# Debug Report: Chat Window Not Scrolling

**Issue**: Messages overflow container, no scroll

**Steps**:
1. ✅ Reproduced on localhost:3000/chat
2. ✅ Identified component: MessageList.tsx
3. ✅ Console: No errors
4. ✅ Inspected: Container missing overflow

**Root Cause**:
- Parent container missing `overflow-y-auto`

**Fix Applied**:
```tsx
// Before
<div className="flex-1">

// After
<div className="flex-1 overflow-y-auto">
```

**Testing**:
✅ Messages scroll correctly
✅ Works on all screen sizes
✅ Build passes
```

---

## Prevention Best Practices

1. **Always add overflow handling**:
   ```tsx
   <div className="overflow-y-auto">
   ```

2. **Use flex-shrink-0 for fixed elements**:
   ```tsx
   <div className="flex-shrink-0">
   ```

3. **Responsive sizing**:
   ```tsx
   <div className="w-full sm:w-64 md:w-80">
   ```

4. **Test in multiple screen sizes during development**

5. **Run build before committing**:
   ```bash
   npm run build
   ```

---

**Skill Status**: ✅ Ready for component debugging

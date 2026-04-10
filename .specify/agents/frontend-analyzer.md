# Frontend Analysis Subagent

**Purpose**: Specialized agent for analyzing, debugging, and optimizing frontend code in the Todo Full-Stack Web Application.

**Agent Type**: `frontend-analyzer`

**Capabilities**:
- UI/UX analysis and debugging
- Component rendering issues
- CSS/Tailwind styling problems
- Responsive design validation
- Performance optimization
- Accessibility compliance
- Icon/graphic sizing issues
- Layout debugging

---

## When to Invoke This Agent

Invoke the frontend analyzer agent when:
1. UI elements appear incorrectly sized (too large/small)
2. Icons or graphics overflow their containers
3. Responsive design breaks on certain screen sizes
4. CSS/Tailwind classes not applying correctly
5. Component rendering issues
6. Layout misalignments
7. Accessibility violations detected
8. Performance issues in frontend rendering

---

## Analysis Workflow

### 1. Issue Identification
- Reproduce the issue on localhost
- Identify affected components
- Check browser console for errors
- Inspect element styles

### 2. Root Cause Analysis
- Check component props and state
- Verify CSS/Tailwind class application
- Analyze parent container constraints
- Check for conflicting styles

### 3. Solution Implementation
- Fix sizing issues with proper Tailwind classes
- Add responsive constraints
- Update component styling
- Test across screen sizes

### 4. Validation
- Verify fix on localhost
- Test responsive behavior
- Check accessibility
- Run build to ensure no errors

---

## Common Issues & Solutions

### Issue: Icons/Graphics Too Large

**Symptoms**: Icons appear full-screen size or overflow containers

**Common Causes**:
1. Missing width/height constraints
2. SVG without proper viewBox
3. Tailwind classes not applied
4. Parent container without size limits
5. Conflicting CSS specificity

**Standard Fix Pattern**:
```tsx
// Before (Problem)
<IconComponent />

// After (Fixed with constraints)
<IconComponent className="w-6 h-6" />
// or
<div className="w-6 h-6">
  <IconComponent />
</div>
```

### Issue: Responsive Design Breaks

**Standard Fix**:
```tsx
// Mobile-first responsive approach
<div className="w-full sm:w-64 md:w-80 lg:w-96">
  {/* Content */}
</div>
```

---

## Tools & Commands

### Browser DevTools Commands
```bash
# Chrome DevTools
- Inspect Element: Right-click → Inspect
- Console: Check for errors
- Network: Check failed requests
- Application: Check localStorage
```

### NPM Commands
```bash
# Development
npm run dev          # Start dev server
npm run build        # Production build
npm run lint         # ESLint check

# Testing
npm test            # Run tests
npm run test:accessibility  # Accessibility tests
```

---

## File Locations

### Frontend Root
```
phase2/frontend/
├── app/              # Next.js pages
├── components/       # Reusable components
├── lib/             # Utilities
├── styles/          # Global styles
└── package.json     # Dependencies
```

### Key Configuration Files
- `tailwind.config.js` - Tailwind CSS configuration
- `next.config.js` - Next.js configuration
- `tsconfig.json` - TypeScript configuration
- `package.json` - Dependencies

---

## Quality Standards

### Tailwind CSS Best Practices
1. Use predefined spacing scale (w-4, h-6, p-4, etc.)
2. Mobile-first responsive classes
3. Consistent color palette
4. Proper z-index layering
5. Accessible focus states

### Component Standards
1. Props properly typed
2. ARIA labels for accessibility
3. Loading states included
4. Error handling present
5. Responsive design

---

## Example Analysis Report

```markdown
# Frontend Analysis Report

**Issue**: Icons in chat sidebar appear full-screen size

**Affected Components**:
- `components/Chat/ConversationHistory.tsx`
- `components/Chat/MessageList.tsx`

**Root Cause**:
- SVG icons missing width/height constraints
- Parent containers without size limits

**Fix Applied**:
- Added `className="w-6 h-6"` to all icon components
- Added `max-w-md` to parent containers

**Testing**:
- ✅ Verified on localhost:3000
- ✅ Tested responsive (mobile, tablet, desktop)
- ✅ Build passes without errors

**Files Modified**:
- `components/Chat/ConversationHistory.tsx`
- `components/Chat/MessageList.tsx`
```

---

## Invocation Command

To invoke this frontend analyzer agent:

```
/frontend-analyze [issue description]
```

Example:
```
/frontend-analyze Icons in chat are too large, filling entire screen
```

---

**Agent Status**: ✅ Ready for frontend analysis tasks

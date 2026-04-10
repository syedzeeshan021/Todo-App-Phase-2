# Usability Testing Script - Registration and Login Flows

**Purpose**: Validate SC-001 timing criteria (registration <2min, login <30s)  
**Test Date**: [DATE]  
**Tester**: [NAME]  
**Participant ID**: [P001, P002, ...]

[Tasks]: T051, T052, T053, T054, T055  
[From]: spec-refinement/spec.md §SC-001  
[Plan]: spec-refinement/plan.md §Phase 6

---

## Test Overview

**Success Criteria (SC-001)**:
- **Registration Flow**: <2 minutes (95th percentile)
- **Login Flow**: <30 seconds (95th percentile)
- **Participants**: 10+ users
- **Measurement**: From page load to success message/dashboard

---

## Test Scenario 1: New User Registration

### Task Description

"You are a new user who wants to start using the Todo application. Please create an account."

### Steps to Complete

1. Navigate to signup page
2. Enter name
3. Enter email address
4. Enter password (must meet requirements: 8+ chars, uppercase, lowercase, number, special char)
5. Confirm password
6. Submit form
7. Wait for confirmation message

### Timing Measurement

| Metric | Start Point | End Point | Target |
|--------|-------------|-----------|--------|
| Registration Time | Landing on /signup | Seeing confirmation message | <2 minutes |

### Data Collection

```
Participant ID: P___
Start Time: __:__:__ (hh:mm:ss)
End Time: __:__:__
Total Time: __ seconds

Errors Encountered:
[ ] Password requirements unclear
[ ] Email format error
[ ] Other: ________________

Subjective Feedback:
- Was the password requirements clear? [ ] Yes [ ] No
- Was the form easy to complete? [ ] Yes [ ] No
- Any confusion points? ________________
```

---

## Test Scenario 2: Existing User Login

### Task Description

"You already have an account. Please sign in to access your tasks."

### Steps to Complete

1. Navigate to signin page
2. Enter email address
3. Enter password
4. Submit form
5. Wait for dashboard to load

### Timing Measurement

| Metric | Start Point | End Point | Target |
|--------|-------------|-----------|--------|
| Login Time | Landing on /signin | Dashboard fully loaded | <30 seconds |

### Data Collection

```
Participant ID: P___
Start Time: __:__:__
End Time: __:__:__
Total Time: __ seconds

Errors Encountered:
[ ] Invalid credentials error
[ ] Network error
[ ] Other: ________________

Subjective Feedback:
- Was the signin process straightforward? [ ] Yes [ ] No
- Loading time acceptable? [ ] Yes [ ] No
- Any confusion points? ________________
```

---

## Test Facilitator Guide

### Setup Instructions

1. **Prepare Test Environment**:
   - Clear browser cache and cookies
   - Use incognito/private browsing mode
   - Ensure stable internet connection (>10 Mbps)
   - Use modern browser (Chrome, Firefox, Safari, Edge - latest version)

2. **Prepare Test Script**:
   - Read scenario description verbatim
   - Do not provide hints unless participant is stuck for >30 seconds
   - Record all errors and comments

3. **Timing Protocol**:
   - Start timer when participant lands on page
   - Stop timer when success condition is met
   - Note any delays (network, server, etc.)

### Running the Test

1. **Introduction** (2 minutes)
   - Explain purpose: "We're testing how easy it is to sign up and sign in"
   - Explain think-aloud protocol: "Please share your thoughts as you go"
   - Start recording (with permission)

2. **Registration Test** (max 5 minutes)
   - Give Scenario 1 instructions
   - Start timer
   - Observe and note issues
   - Stop timer at completion
   - Ask subjective feedback questions

3. **Login Test** (max 2 minutes)
   - Give Scenario 2 instructions
   - Start timer
   - Observe and note issues
   - Stop timer at completion
   - Ask subjective feedback questions

4. **Debrief** (3 minutes)
   - Ask overall impressions
   - Identify pain points
   - Thank participant

### Success Metrics

**Pass Criteria**:
- ✅ 95th percentile registration time <2 minutes (120 seconds)
- ✅ 95th percentile login time <30 seconds
- ✅ 90%+ completion rate without assistance
- ✅ 80%+ positive subjective feedback

**Fail Criteria**:
- ❌ Any participant unable to complete registration
- ❌ Any participant unable to complete login
- ❌ Average registration time >90 seconds
- ❌ Average login time >25 seconds

---

## Results Summary Template

### Participant Results

| Participant ID | Registration Time (s) | Login Time (s) | Errors | Assistance Needed |
|----------------|----------------------|----------------|--------|-------------------|
| P001 | | | | |
| P002 | | | | |
| P003 | | | | |
| P004 | | | | |
| P005 | | | | |
| P006 | | | | |
| P007 | | | | |
| P008 | | | | |
| P009 | | | | |
| P010 | | | | |

### Statistical Analysis

**Registration Flow**:
- Mean: ___ seconds
- Median: ___ seconds
- 95th Percentile: ___ seconds
- Min: ___ seconds
- Max: ___ seconds
- **Pass/Fail**: ___ (Target: 95th percentile <120s)

**Login Flow**:
- Mean: ___ seconds
- Median: ___ seconds
- 95th Percentile: ___ seconds
- Min: ___ seconds
- Max: ___ seconds
- **Pass/Fail**: ___ (Target: 95th percentile <30s)

### Issues Summary

| Issue | Frequency | Severity | Resolution |
|-------|-----------|----------|------------|
| | | | |
| | | | |

### Recommendations

1. 
2. 
3. 

---

## Sign-off

**Test Completed**: [DATE]  
**Total Participants**: ___  
**SC-001 Status**: [ ] PASS [ ] FAIL  

**Tester Signature**: ________________  
**Date**: ________________

---

**Note**: If SC-001 fails, identify bottlenecks and optimize before production deployment.

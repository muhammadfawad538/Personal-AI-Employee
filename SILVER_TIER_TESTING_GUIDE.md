# Silver Tier Testing Guide

This guide provides sample content for testing all Silver Tier features.

## Test 1: Simple Task (Should go to Done folder)
```
---
type: simple_task
status: pending
priority: low
---

# Simple Task Request

Please schedule a meeting with the IT team to discuss server maintenance.

## Details
- Meeting time: Next Tuesday at 2 PM
- Location: Conference Room A
- Attendees: IT Manager, Operations Lead
- Duration: 1 hour
- Topic: Quarterly server maintenance review

## Notes
- Prepare agenda beforehand
- Bring server logs from last quarter
- Discuss backup procedures
```

## Test 2: Complex Task (Should generate a Plan)
```
---
type: complex_project
status: pending
priority: high
---

# Product Launch Strategy

Develop a comprehensive strategy for launching our new mobile app.

## Requirements
- Market positioning analysis
- Competitor feature comparison
- Pricing strategy research
- Target audience identification
- Marketing channel selection
- Beta testing program setup
- Launch timeline creation
- Success metrics definition

## Deliverables
- Positioning document
- Competitor analysis report
- Pricing recommendation
- Marketing plan
- Beta testing protocol
- Launch timeline

## Timeline
Complete initial strategy in 3 weeks.
```

## Test 3: Financial Task (Should go to Approval Queue)
```
---
type: payment_request
status: urgent
priority: critical
---

# URGENT: Vendor Payment Request

Process payment to consulting firm for completed project work.

## Payment Details
- Vendor: Digital Solutions Inc.
- Amount: $12,500.00
- Invoice: DS-2026-0847
- Due Date: March 15, 2026
- Description: Website redesign and development project
- PO Number: 54321-PRJ

## Approval Required
- Previous contract: $15,000 budget approved
- Actual cost: $12,500 (under budget)
- Project completed: Yes, on time
- Quality rating: Excellent
```

## How to Test:
1. Copy one of these samples into a new Notepad file
2. Save it as `test_name.md` in `vault/Needs_Action` folder
3. Run `python continuous_auto_processor.py` in command prompt
4. Wait 30 seconds
5. Check which folder it ends up in:
   - `Done` = Simple task processed
   - `Plans` = Complex task with plan generated
   - `Approval_Queue` = Sensitive task requiring approval

## Important Notes:
- Files must have `.md` extension (not `.txt`)
- A processor must be running to process the files
- Content should be properly formatted with frontmatter (the `---` sections)
- Only run ONE instance of the processor to avoid duplicates
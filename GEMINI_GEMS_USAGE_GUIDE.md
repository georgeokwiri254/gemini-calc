# Gemini Gems - Hotel Rate Calculator Usage Guide

## Quick Start

This guide shows you how to use the hotel rate calculator in Gemini Gems.

---

## Setup Instructions

### Step 1: Upload the Python Code
Upload `gemini_rate_calculator.py` to your Gemini Gem.

### Step 2: Upload the Rate CSV Files
Upload all CSV files from the `rate_csvs/` directory:
- `TOGRM_rates.csv`
- `TOHMFS_rates.csv`
- `TOMIDER_rates.csv`
- `TOMILUX_rates.csv`

### Step 3: Add the System Instructions
Copy the entire content from `GEMINI_GEMS_PROMPT_TEMPLATE.md` into your Gem's system instructions.

### Step 4: Enable Code Execution
Make sure "Code Execution" is enabled in your Gem settings.

---

## Test Cases

Use these test cases to verify your Gem is working correctly:

### Test Case 1: Basic Rate Calculation (TOGRM)

**User Input**:
```
Calculate rates for TOGRM, check-in November 16, 2025, check-out November 19, 2025,
Deluxe Room, double occupancy, 2 rooms, with breakfast at AED 50 per person
```

**Expected Output**:
- 3 nights calculation
- Daily breakdown showing:
  - Room Rate: AED 770 per night
  - Meal Plan: AED 100 per night (50 × 2 rooms)
  - Total Rate: AED 870 per night
  - TDF: AED 20 per night
  - Net Rate: AED 890 per night
- Grand Total: AED 2,610.00
- Total Net Rate: AED 2,670.00

---

### Test Case 2: No Meal Plan (TOHMFS)

**User Input**:
```
What's the rate for TOHMFS, January 3-6, 2026, Superior Room, 1 room, no meal plan
```

**Expected Output**:
- 3 nights calculation
- Room Rate: AED 425 per night (Holiday Moments Flash Sale)
- No meal plan charges
- TDF: AED 20 per night
- Note about "Holiday Moments - Flash Sale"

---

### Test Case 3: Peak Season with Supplement (TOHMFS)

**User Input**:
```
Calculate rates for TOHMFS, December 28, 2025 to December 31, 2025,
Club Room, 1 room
```

**Expected Output**:
- 3 nights calculation
- Room Rate: AED 1,102 per night
- Note about "NEW YEAR supplement (+400)"
- Grand Total reflects peak season pricing

---

### Test Case 4: Single vs Double Occupancy (TOGRM)

**User Input**:
```
Compare rates for TOGRM, November 16-18, 2025, Superior Room,
single occupancy vs double occupancy
```

**Expected Output**:
- Two calculations showing:
  - Single: AED 650 per night
  - Double: AED 710 per night
- Difference: AED 60 per night

---

### Test Case 5: Check Available Rooms

**User Input**:
```
What room types are available at TOMIDER?
```

**Expected Output**:
```
Available room types for TOMIDER:
1. Superior Room (AED)
2. Deluxe Room (AED)
```

---

### Test Case 6: Specific Date Rate Query

**User Input**:
```
What's the rate for a Deluxe Room at TOMILUX on October 15, 2025?
```

**Expected Output**:
```
Rate Information for 2025-10-15:
Rate Plan: TOMILUX
Room Type: Deluxe Room (AED)
Rate: AED 590.00
Notes: HIGH SEASON
```

---

### Test Case 7: Multi-Room Booking

**User Input**:
```
Calculate for TOGRM, January 25-28, 2026, Business Suite,
double occupancy, 5 rooms, breakfast AED 75 per person
```

**Expected Output**:
- 3 nights calculation
- Room Rate: AED 1,050 per night
- Meal Plan: AED 375 per night (75 × 5 rooms)
- Total Rate: AED 1,425 per night
- Note about "GULF FOOD supplement (+250)"

---

### Test Case 8: Long Stay (7 nights)

**User Input**:
```
Calculate a week-long stay at TOHMFS, January 10-17, 2026,
Deluxe Room, no meal plan
```

**Expected Output**:
- 7 nights calculation
- Daily breakdown for each night
- Totals showing weekly rates

---

### Test Case 9: Error Handling - Invalid Date

**User Input**:
```
Calculate rates for TOGRM from November 30 to November 25
```

**Expected Response**:
- Error message about check-out being before check-in
- Request for corrected dates

---

### Test Case 10: Error Handling - Missing Occupancy

**User Input**:
```
Calculate rates for TOGRM, November 16-18, 2025, Deluxe Room
```

**Expected Response**:
- Request for occupancy type (Single or Double)
- Explanation that TOGRM requires occupancy specification

---

## Common User Queries and Expected Responses

### Query 1: "What are your cheapest rooms?"

**Expected Response**:
- List all rate plans
- Show available room types for each
- Offer to calculate specific dates for comparison

### Query 2: "I need accommodation for a conference from Jan 25-30, 2026"

**Expected Response**:
- Identify this falls during GULF FOOD event
- Mention supplement (+250)
- Ask for room type preference
- Ask for number of rooms
- Offer to calculate with and without meal plan

### Query 3: "Do you have family rooms?"

**Expected Response**:
- TOGRM has "Family Suite (AED)"
- Offer to show rates
- Ask for dates and occupancy

### Query 4: "What's included in the rate?"

**Expected Response**:
- Room accommodation
- Meal plan (if specified)
- TDF (AED 20 per room per night)
- Explain what's NOT included (extras, laundry, etc.)

### Query 5: "Can you explain the TDF?"

**Expected Response**:
- Tourism Dirham Fee
- AED 20 per room per night
- Government-mandated
- Collected separately from room rate

---

## Integration Examples

### Example 1: Python Code Execution in Gem

```python
from gemini_rate_calculator import calculate_hotel_rate

# User asks: "Calculate rate for TOGRM, Nov 16-19, Deluxe Double, 2 rooms"

result = calculate_hotel_rate(
    plan_name="TOGRM",
    check_in_date="2025-11-16",
    check_out_date="2025-11-19",
    room_type="Deluxe Room (AED)",
    occupancy="Double",
    num_rooms=2,
    meal_plan_rate=0.0
)

print(result)
```

### Example 2: Getting Available Rooms

```python
from gemini_rate_calculator import get_available_rooms

# User asks: "Show me all room types at TOGRM"

rooms = get_available_rooms("TOGRM")
print(rooms)
```

### Example 3: Date-Specific Rate

```python
from gemini_rate_calculator import get_rate_for_date

# User asks: "What's the rate on Dec 30, 2025 at TOHMFS for Superior Room?"

rate_info = get_rate_for_date(
    plan_name="TOHMFS",
    date="2025-12-30",
    room_type="Superior Room (AED)"
)

print(rate_info)
```

---

## Troubleshooting

### Issue 1: "No rate found for date"

**Cause**: Date falls outside available rate periods

**Solution**:
- Check the CSV files for available date ranges
- Inform user of available periods
- Suggest alternative dates

### Issue 2: "Room type not found"

**Cause**: Incorrect room type name or missing "(AED)" suffix

**Solution**:
- Use `get_available_rooms()` to show correct names
- Ensure exact match including "(AED)"

### Issue 3: "Invalid date format"

**Cause**: Date not in YYYY-MM-DD or DD/MM/YYYY format

**Solution**:
- Parse user input more flexibly
- Convert to acceptable format
- Example: "November 16, 2025" → "2025-11-16"

---

## Best Practices

1. **Always Confirm Details**:
   - Repeat booking details before calculation
   - Confirm dates, room type, number of rooms

2. **Provide Context**:
   - Mention season (PEAK, HIGH, etc.)
   - Highlight any supplements
   - Note any special offers

3. **Be Proactive**:
   - Suggest alternatives if rates are high
   - Offer to compare room types
   - Mention available upgrades

4. **Format Clearly**:
   - Use bullet points for summaries
   - Show daily breakdowns when relevant
   - Highlight total amounts

5. **Handle Errors Gracefully**:
   - Provide helpful error messages
   - Suggest corrections
   - Offer alternatives

---

## Advanced Usage

### Multi-Property Comparison

```python
# Compare rates across properties for same dates

properties = ["TOHMFS", "TOMIDER", "TOMILUX"]
results = []

for prop in properties:
    result = calculate_hotel_rate(
        plan_name=prop,
        check_in_date="2025-10-15",
        check_out_date="2025-10-18",
        room_type="Superior Room (AED)",
        num_rooms=1
    )
    results.append(result)

# Present comparison to user
```

### Season Analysis

```python
# Check rates for different periods

dates = [
    ("2025-10-15", "2025-10-18"),  # Regular period
    ("2025-12-28", "2025-12-31"),  # New Year
    ("2026-01-25", "2026-01-28")   # Gulf Food
]

for check_in, check_out in dates:
    result = calculate_hotel_rate(
        plan_name="TOHMFS",
        check_in_date=check_in,
        check_out_date=check_out,
        room_type="Superior Room (AED)"
    )
    # Show seasonal variations
```

---

## Sample Conversation Flow

**User**: Hi, I need a hotel room in Dubai for 3 nights

**Gem**: I'd be happy to help you find the right room! I can check rates for 4 properties. To provide accurate pricing, I need:
1. Your check-in and check-out dates
2. Preferred room type (Superior, Deluxe, Suite, etc.)
3. Number of rooms
4. Would you like to include a meal plan?

**User**: January 3-6, 2026, Deluxe room, just 1 room, yes include breakfast

**Gem**: Perfect! For breakfast, what rate per person per night would you prefer? Common options are:
- AED 50 (basic breakfast)
- AED 75 (buffet breakfast)

Also, which property interests you? I have:
- TOGRM (Grand Millennium Tower) - most room types
- TOHMFS (Holiday Moments) - special flash sale rates
- TOMIDER (Mider Tower) - competitive pricing
- TOMILUX (Milux Tower) - value rates

**User**: TOHMFS with AED 50 breakfast

**Gem**: [Executes calculation and presents detailed breakdown]

Excellent choice! This period falls under our Holiday Moments Flash Sale...
[Shows full calculation]

Would you like me to:
1. Compare with other room types?
2. Check rates for a different property?
3. Calculate for additional rooms?

---

## Performance Tips

1. **Cache Rate Data**: The calculator loads CSV files once and caches them
2. **Batch Queries**: For comparisons, make multiple calculations in one response
3. **Validate Early**: Check dates and room types before calculation
4. **Reuse Objects**: Create one calculator instance for multiple queries

---

## Limitations

1. **Date Ranges**: Limited to dates in the CSV files (Oct 2025 - Jan 2026 typically)
2. **Real-time Availability**: Calculator doesn't check actual room availability
3. **Special Requests**: Cannot handle custom discounts or packages not in rate plans
4. **Currency**: All rates in AED only

---

## Next Steps After Calculation

After providing a calculation, always:

1. **Summarize Key Points**:
   - Total cost
   - Average per night
   - Any special notes

2. **Offer Additional Services**:
   - Compare with other room types
   - Show impact of adding/removing meal plan
   - Calculate for different dates

3. **Provide Booking Information**:
   - Mention cancellation policies (from knowledge base)
   - Check-in/check-out times
   - Payment terms

---

## File Structure Reference

```
Knowledge RAG/
├── rate_csvs/
│   ├── TOGRM_rates.csv
│   ├── TOHMFS_rates.csv
│   ├── TOMIDER_rates.csv
│   └── TOMILUX_rates.csv
├── gemini_rate_calculator.py          # Main calculator code
├── GEMINI_GEMS_PROMPT_TEMPLATE.md     # System instructions
└── GEMINI_GEMS_USAGE_GUIDE.md         # This file
```

---

**You're ready to deploy your Hotel Rate Calculator Gem!**

Test with the provided test cases, then start handling real user queries.

# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the heading itself (e.g., "### **FIN-001 Meals**") in the rule's text field, or only the content that follows the heading?

A. Include the heading in the text field  
B. Exclude the heading from the text field (only content after heading) ⭐ **Recommended** - The full_content already has "FIN-001 Meals\n\n{text}", so text should be just the paragraph  
C. Store both versions  
D. Other (please describe)

**Reason:** The docstring says text runs "from the end of its heading", and the test expects full_content to start with "FIN-001 Meals", suggesting text is just the paragraph.

[Answer]: A

---

## Question 2: Whitespace handling in rule text
How should we handle whitespace at the start and end of each rule's text?

A. Keep all original whitespace including leading/trailing newlines  
B. Strip all leading and trailing whitespace ⭐ **Recommended** - The docstring says "with spaces trimmed"  
C. Normalize to exactly one newline between sections  
D. Other (please describe)

**Reason:** The docstring says "with spaces trimmed", which suggests we should clean up extra whitespace.

[Answer]: B

---

## Question 3: Score calculation precision
When calculating the score as "1 minus cosine distance", should we clamp negative values to 0?

A. Allow negative scores if cosine distance > 1  
B. Clamp to 0 if the result is negative ⭐ **Recommended** - The requirement says "score from 0 to 1"  
C. Raise an error if distance > 1  
D. Other (please describe)

**Reason:** Cosine distance should be 0-2, but floating point errors could produce values slightly above 1, giving negative scores.

[Answer]: B & C

---

## Question 4: Rule ID extraction in found_rule_ids()
When scanning the reply for rule IDs, should we extract IDs from anywhere in the text or only from specific contexts?

A. Any occurrence of the pattern (FIN-001, AUTO-001, etc.) anywhere in the reply ⭐ **Recommended** - Simple and reliable  
B. Only IDs explicitly cited with parentheses like "(FIN-001)"  
C. Only IDs at the start of sentences  
D. Other (please describe)

**Reason:** The test shows "FIN-099 and FIN-001" and "FIN-001)" as examples - the pattern should catch any rule ID format.

[Answer]: A

---

## Question 5: Order preservation in found_rule_ids()
When a reply mentions the same rule ID multiple times, should it appear multiple times in the result or only once?

A. Include each rule ID only once, first mention ⭐ **Recommended** - The docstring says "in the order the reply first names them"  
B. Include it every time it appears  
C. Include it once, but ordered by last mention  
D. Other (please describe)

**Reason:** The docstring says "the order the reply first names them", implying each ID appears once.

[Answer]: A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The RULE_ID_PATTERN is already correct**: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches headings like "### **FIN-001 Meals**"

2. **ChromaDB returns cosine distance, not similarity**: The collection uses `{"hnsw:space": "cosine"}`, which returns distance (0 = identical, 2 = opposite)

3. **TOP_K is already set**: `handbook_search.TOP_K = 5` is given and should not be changed

4. **The handbook structure is stable**: 12 rules total, each starting with a level-3 heading matching RULE_ID_PATTERN

5. **No special handling needed for the last rule**: It extends to the end of the handbook text

Please fill in your answers next to [Answer]: for each question, or type "use recommended" to accept all recommendations.

## Three Clients No Excuses

**Which client was hardest to write for and why?**

Client 3 was the hardest to write for because all relevant information, including the company name, industry, contact, and pain points, was unknown.
The challenge was to write a professional and engaging email without inventing details, so I used a neutral greeting and open-ended questions to learn about their needs and identify the appropriate contact.

**System prompt addition for handling outdated data:**

```python
UNCERTAINTY_ADDITION = """
The client's information may be outdated.
Naturally acknowledge this possibility by asking whether their stated
challenges, priorities, or responsibilities are still relevant.
Avoid presenting potentially outdated information as confirmed current facts.
Never assume the contact was previously a decision-maker.

If no client information is available, ask about their current priorities
and who would be the appropriate person to contact.

Express uncertainty through natural conversational questions.
Do not include apologies, disclaimers, or references to outdated records.
"""
```

---

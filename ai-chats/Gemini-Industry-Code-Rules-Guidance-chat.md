**NOTE: As this chat was done in AI mode of google search, it is copied here.**

# User
industry code has any specific limits or pattern that can be used in validation?
4:25 pm
# Assistant response
Yes, the 5-digit industry code (positions 2–6) follows the National Industrial Classification (NIC) system, which uses a strict hierarchical structure rather than random numbers.
While any 5 digits (00000–99999) pass basic regex, you can significantly tighten validation by checking against valid 2-digit NIC Division prefixes and accounting for historical classification versions.

1. Hierarchical Structure of the 5 Digits

Under the current NIC-2008 standard (issued by the Ministry of Statistics and Programme Implementation), the 5 digits represent four nested levels:

Digits	Hierarchy Level	Example (62011)	Meaning
1–2
	Division	62	Computer programming, consultancy & related activities
1–3
	Group	620	Computer programming, consultancy & related activities
1–4
	Class	6201	Computer programming activities
1–5
	Sub-class	62011	Writing, modifying, testing of computer programs


2. Practical Validation Limits & Rules

• Valid 2-Digit Division Ranges (01 to 99). In NIC-2008, valid divisions fall between 01 and 99, excluding 00 and several unassigned gaps. Specifically, there are no valid NIC-2008 divisions in the following ranges:
	• 00 (Invalid across all NIC revisions)
	• 04
	• 34
	• 40
	• 44
	• 48
	• 54
	• 57
	• 67
	• 76
	• 83
	• 89
	• 98 (Reserved for undifferentiated household goods/services for own use, generally not used by commercial corporate entities)
• Legacy NIC-2004 / NIC-1998 Codes (Pre-2008 Registrations). Because a company's CIN rarely changes after incorporation, companies registered before 2008 carry older 5-digit NIC-2004 or NIC-1998 codes.
	• Safe Rule: Do not reject a CIN solely because its 5-digit sub-class isn't in the NIC-2008 table unless you cross-check the incorporation year (characters 9–12) or include legacy NIC-2004 codes in your whitelist.
	• Example: Many legacy Indian IT companies still have 72200 (NIC-2004 for software consultancy), whereas post-2008 IT companies use 62011 or 62099 (NIC-2008).
• Sub-Class Whitelist (Strictest Check). There are 1,304 valid 5-digit sub-classes in NIC-2008 (and ~1,100 in NIC-2004). If your system requires strict validation—such as during KYC or loan underwriting—validate the 5-digit string directly against the official NIC-2008 Code List published by the Government of India, using a fallback to NIC-2004 if the incorporation year is <= 2008.
• Avoid All-Zeros (00000) or Repeating Digits (99999). No legitimate NIC code in any revision starts with 00 or consists of 99999 (Division 99 only goes up to 99000 for extraterritorial organizations).
Would you like:
A JSON/array whitelist of valid 2-digit NIC divisions (covering both NIC-2008 and legacy NIC-2004) for quick prefix validation?A complete validation script that combines regex, year checks, state/class codes, and NIC division checks?

# User
what would be a good starting point for incorporation year that can be used in validation
# Assistant response
1850 is the best strict statutory starting point for validating the incorporation year of an Indian company, as the Joint Stock Companies Act of 1850 was the very first legislation enabling formal company registration in India.
Depending on how strict or permissive your validation rules need to be (especially if you are extracting the 4-digit year from characters 9–12 of a 21-character Indian CIN), consider these thresholds:

Recommended Minimum Year Thresholds

• 1850 (Strict Statutory Minimum): This is the safest default for formal corporate validation. No company could be legally incorporated under Indian corporate statute prior to the enactment of the Joint Stock Companies Act, 1850.
• 1857 (Limited Liability Minimum): Use this only if you are strictly validating limited liability entities, as limited liability was first introduced under the Joint-Stock Companies Act, 1857.
• 1800 or 1700 (Permissive / Legacy Buffer): If your system accepts "year established" or handles rare edge cases where a pre-1850 enterprise (such as legacy entities tracing back to the 1700s or early 1800s) had an older founding year migrated into legacy Registrar of Companies (RoC) records, using 1800 avoids false rejections while still catching typos (like 0202 or 1024).

Complete Validation Rule

For standard CIN or MCA form validation, pair your lower bound with the current year as an upper bound:
• Valid Range: 1850 <= year <= current_year (e.g., 2026)
• Format: 4-digit integer (^\d{4}$)
If you let me know:
• Whether you are validating standalone date inputs or parsing directly from a 21-character CIN
• Your programming language or regex engine
I can share the exact validation pattern or snippet for your setup.

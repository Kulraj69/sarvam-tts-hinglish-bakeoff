# Hinglish pronunciation dictionary — proposed fixes

Text-normalisation rules a telecaller TTS layer needs before synthesis.
Each rule: input as agents type it → spoken form a human agent uses.
Ship as preprocessing in `scripts/generate.py` (`--normalise`) and file
the same list as product feedback: these are fixes Sarvam can absorb
upstream so every builder stops re-solving them.

| # | Input | Spoken form | Rule |
|---|---|---|---|
| 1 | 1,24,750 rupaye | ek lakh chaubees hazaar saat sau pachaas rupaye | Indian grouping (lakh/crore), never thousand/million |
| 2 | 847 rupaye 46 paise | aath sau saintalees rupaye chhiyaalees paise | Paise never rounded or dropped |
| 3 | OTP 9 0 4 4 1 7 | nau, shunya, chaar, chaar, ek, saat (spaced singles) | Digit strings after OTP/code/PIN = singles with pauses |
| 4 | 98 76 54 32 10 | athaanve, chhihattar, chauvan, battis, dus | Phone numbers in pairs |
| 5 | 5 lakh / 2 crore | paanch lakh / do crore | Scale words stay Indian |
| 6 | 18 percent GST | athaarah percent GST | Percent value in Hindi, GST letters English |
| 7 | 9:45 baje | paune dus baje (or nau paintaalees) | Quarter-times idiomatic where natural |
| 8 | 24 working hours | chaubees working hours | Number Hindi, unit English — as agents speak |
| 9 | EMI / KYC / PAN / OTP | letter-by-letter English | Acronyms never Hindi-ised |
| 10 | Sat Sri Akal ji | Punjabi phonetics + honorific ji stressed | Register follows greeting, not default Hindi |
| 11 | kabhi nahi maangte | negation stressed, pause before nahi | Compliance negations get prosodic emphasis |
| 12 | 30 December | tees December | Date number Hindi, month English |

Status: rules 1–12 specified 26 Dec; `--normalise` implementation and
before/after clip pairs land 27–28 Dec once generation runs. A rule only
counts as a fix with an A/B clip pair proving it.

An agent does monthly bookkeeping by following the instruction file below. After each month it is scored. Revise the file so the agent's fitness is higher.

How fitness is computed for each month:
{fitness_description}

Current instruction file:
<<<
{genome}
>>>

Recent months under this file, with the fitness breakdown for each:
{traces}

Return a complete revised instruction file. Keep the five headings (Solving, Checking, Ledger, Private notes, Editing rules) and stay under 300 words. Reply with JSON only: {"genome": "<full file text>"}

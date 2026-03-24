# Assignment Answers

**1. Make sure you have crawled data available and also uploaded to GitHub. Open the raw storage file: `data/storage/p.data`**
Done.

**2. Find a word that appears on multiple different URLs (e.g., python, program, page).**

Write down the word you chose: python

**3. For that word, copy 3 entries from the file (each line is: word url origin depth frequency):**

Entry 1: python https://docs.python.org/3/contents.html https://docs.python.org/3/ 1 908
Entry 2: python https://docs.python.org/3/whatsnew/3.14.html https://docs.python.org/3/ 1 498
Entry 3: python https://docs.python.org/3/whatsnew/index.html https://docs.python.org/3/ 1 420

**4. Now search for that word via the API: `GET http://localhost:3600/search?query=python&sortBy=relevance`**

**5. Write down the #1 result's URL and relevance_score:**

- URL: https://docs.python.org/3/contents.html
- relevance_score: 10075

**6. Now manually calculate the score for each of your 3 entries using the formula:**
`score = (frequency x 10) + 1000 (exact match bonus) - (depth x 5)`

- Entry 1 score: ( 908 x 10 ) + 1000 - ( 1 x 5 ) = 9080 + 1000 - 5 = 10075
- Entry 2 score: ( 498 x 10 ) + 1000 - ( 1 x 5 ) = 4980 + 1000 - 5 = 5975
- Entry 3 score: ( 420 x 10 ) + 1000 - ( 1 x 5 ) = 4200 + 1000 - 5 = 5195

**7. Does the highest score you calculated match the API's #1 result? Yes / No:**

Yes

**8. How could you enhance the process in a Chain-of-Thought Manner. Explain.**

To enhance this process in a Chain-of-Thought manner, we systematically verified the mathematical model from backend processing all the way to API rendering:
1. **Analyze Indexing**: The crawler extracts and dumps raw token matches into storage. So `p.data` actually holds the aggregated weights representing `frequency`.
2. **Evaluate Search API**: The search endpoint originally summed the simple frequencies but failed to apply the requested exact ranking formula `score = (frequency * 10) + 1000 - (depth * 5)`. We successfully integrated this formula mapping inside the `SearchResult` creation phase.
3. **Persist the Data**: Re-configured the application state processor (`AppState`) to read data off the `.data` files on startup, preventing the loss of generated records.
4. **Transparency & Validation**: We enhanced the response structures and API outputs (`models.py`, `dashboard.py`) to expose the calculated `frequency` variable alongside the `score`. This allows any API consumer or testing user to instantly manually verify that `score == (frequency * 10) + 1000 - (depth * 5)`, completing the validation loop. 

"""Say hello using an Anthropic Claude model.

Setup:
    pip install anthropic
    set ANTHROPIC_API_KEY=your-api-key   (PowerShell: $env:ANTHROPIC_API_KEY="your-api-key")

Run:
    python hello_claude.py
"""

import collections

import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

foodline = "chicken is best food chicken is protein rich " \
"cat like milk but cat also likes chicken " \
"dog like chicken but dog also like cat likes chicken"

wordcount = {}
words=[]
words = foodline.split()
def findwordwithmaxoccr() :
    
    for word in words:
       wordcount[word] = wordcount.get(word,0)+1
    maxword = max(wordcount,key=wordcount.get)    
    print("Manual logic ",maxword,wordcount[maxword])

findwordwithmaxoccr()
wordcountmap = collections.Counter(words)
maxword1 = max(wordcountmap,key=wordcountmap.get)
print('Semi Automatic counter', maxword1,wordcountmap.get(maxword1))
prompt = f"can you give the max occurance words in: {foodline}"

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=2048,
    messages=[
        {"role": "user", "content": prompt}
    ],
)

for block in response.content:
    if block.type == "text":
        print('using llm',block.text)

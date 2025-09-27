import feedparser
import re
import requests
from bs4 import BeautifulSoup

def getTOI(genre, allLinks):
  if genre not in allLinks["toi"]:
    raise Exception("Invalid Genre")

  news = []
  url = allLinks["toi"][genre]
  feed = feedparser.parse(url)

  for entry in feed.entries:
    summary = entry.summary if "summary" in entry else ""
    summary_pattern = r'(?:<a\b[^>]*>.*?<\/a>|<img\b[^>]*>)?(.*)'
    match = re.search(summary_pattern, summary, re.DOTALL)
    summary = match.group(1) if match else summary

    if summary.strip() == "":
      response = requests.get(entry.link)

      if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        sum_div = soup.find("div", class_="WEwSo")
        if sum_div:
          summary = sum_div.text
          print("fetched summary : ", summary)
        else:
          print("We are going to use summarization model to generate a summary")
          summary = "TBD"
      else:
        summary = "No Summary Found"

    news.append({
        "title": entry.title,
        "link": entry.link,
        "summary": summary
    })

  return news
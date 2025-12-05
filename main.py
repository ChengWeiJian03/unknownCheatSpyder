import cloudscraper
from bs4 import BeautifulSoup
import re
import os
import time
import random

BASE_URL = "https://www.unknowncheats.me/forum/overwatch/516727-overwatch-2-reversal-structs-offsets-{}.html"
START_PAGE = 1
END_PAGE = 282
OUTPUT_FILE = "output.txt"

def get_scraper():
    # Try a specific browser configuration
    return cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'windows',
            'desktop': True
        }
    )

def get_content(url, scraper):
    print(f"Fetching {url}...")
    try:
        response = scraper.get(url)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def parse_posts(html_content, file_handle):
    soup = BeautifulSoup(html_content, 'html.parser')
    
    post_divs = soup.find_all('div', id=re.compile(r'^post_message_\d+'))
    
    if not post_divs:
        print("No posts found on this page.")
        return

    for div in post_divs:
        post_id = div['id'].replace('post_message_', '')
        separator = "\n" + "="*50 + "\n"
        header = f"Post ID: {post_id}\n"
        separator_end = "="*50 + "\n"
        
        file_handle.write(separator)
        file_handle.write(header)
        file_handle.write(separator_end)
        
        print(f"Parsed Post ID: {post_id}")

        quotes = []
        quote_tables = div.find_all('table')
        
        for table in quote_tables:
            if table.parent is None:
                continue

            alt2_td = table.find('td', class_='alt2')
            if alt2_td:
                quote_divs = alt2_td.find_all('div', recursive=False)
                if len(quote_divs) >= 2:
                    author_div = quote_divs[0]
                    content_div = quote_divs[1]
                    
                    author_text = author_div.get_text(" ", strip=True)
                    author_text = author_text.replace("View Post", "").strip()
                    
                    quote_content = content_div.get_text(strip=True)
                    
                    quotes.append({
                        'author': author_text,
                        'content': quote_content
                    })
                    
                    quote_str = f"\n--- Quote ---\n{author_text}\n{quote_content}\n"
                    file_handle.write(quote_str)
                    
                    table.decompose()
        
        main_content = div.get_text(separator='\n', strip=True)
        main_content = main_content.replace("Quote:", "").strip()
        
        content_str = f"\n--- Content ---\n{main_content}\n"
        file_handle.write(content_str)

def main():
    # Clear output file
    with open(OUTPUT_FILE, "w", encoding="utf-8", errors="ignore") as f:
        f.write("Extraction Started\n")

    scraper = get_scraper()

    with open(OUTPUT_FILE, "a", encoding="utf-8", errors="ignore") as f:
        for page in range(START_PAGE, END_PAGE + 1):
            url = BASE_URL.format(page)
            
            content = get_content(url, scraper)
            
            if content:
                parse_posts(content, f)
            else:
                print(f"Failed to retrieve content for page {page}")
            
            delay = random.uniform(1, 3)
            print(f"Sleeping for {delay:.2f} seconds...")
            time.sleep(delay)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScraping interrupted by user.")
    except Exception as e:
        print(f"Fatal Error: {e}")

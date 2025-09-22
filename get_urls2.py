import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
import time

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

def generate_archive_urls(start_year, start_month, end_year, end_month):
    """Generate archive page URLs from start_year/start_month to end_year/end_month."""
    urls = []
    current = datetime(start_year, start_month, 1)
    end = datetime(end_year, end_month, 1)
    
    while current <= end:
        url = f"https://_______________.livejournal.com/{current.year}/{current.month:02d}/"
        urls.append(url)
        # Move to next month
        current = datetime(current.year + (current.month // 12), ((current.month % 12) + 1), 1)
    
    return urls

def extract_post_urls(archive_url):
    """Extract post URLs from an archive page."""
    try:
        logging.info(f"Fetching archive page: {archive_url}")
        response = requests.get(archive_url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        post_urls = []
        entry_text = soup.find('div', class_='entry-text')
        if not entry_text:
            logging.warning(f"No entry-text found on {archive_url}")
            return post_urls

        # Find all <dd> tags containing post links
        for dd in entry_text.find_all('dd'):
            link = dd.find('a', href=True)
            if link and 'livejournal.com' in link['href'] and link['href'].endswith('.html'):
                post_urls.append(link['href'].strip())

        logging.info(f"Found {len(post_urls)} post URLs on {archive_url}")
        return post_urls

    except Exception as e:
        logging.error(f"Error processing {archive_url}: {e}")
        return []

def scrape_post_urls(start_year, start_month, end_year, end_month, output_file):
    """Scrape post URLs from archive pages and save to output_file."""
    archive_urls = generate_archive_urls(start_year, start_month, end_year, end_month)
    all_post_urls = []

    for url in archive_urls:
        post_urls = extract_post_urls(url)
        all_post_urls.extend(post_urls)
        time.sleep(1)  # Delay to avoid rate-limiting

    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        for url in all_post_urls:
            f.write(f"{url}\n")

    logging.info(f"Saved {len(all_post_urls)} URLs to {output_file}")

if __name__ == "__main__":
    # Define time range
    start_year, start_month = 2007, 1
    end_year, end_month = 2007, 12
    output_file = 'post_urls.txt'
    
    scrape_post_urls(start_year, start_month, end_year, end_month, output_file)
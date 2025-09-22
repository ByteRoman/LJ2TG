import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import logging
import os
import urllib.parse

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

IMAGES_DIR = "lj_images"
os.makedirs(IMAGES_DIR, exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

def download_image(img_url):
    """Download image to lj_images directory and return local path."""
    try:
        response = requests.get(img_url, headers=headers, stream=True, allow_redirects=True)
        response.raise_for_status()

        final_url = response.url
        filename = os.path.basename(urllib.parse.urlparse(final_url).path)
        if not filename or not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
            return None  # Skip non-image URLs silently

        local_path = os.path.join(IMAGES_DIR, filename)
        if os.path.exists(local_path):
            return local_path

        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(8192):
                f.write(chunk)

        logging.info(f"Downloaded image: {filename}")
        return local_path

    except Exception as e:
        logging.error(f"Error downloading image {img_url}: {e}")
        return None

def resolve_redirect(url):
    """Follow redirect chain to get final image URL."""
    try:
        response = requests.get(url, headers=headers, allow_redirects=True)
        return response.url
    except Exception as e:
        logging.warning(f"Redirect resolution failed for {url}: {e}")
        return None

def extract_post_data(url):
    try:
        url = url.strip()
        logging.info(f"Processing URL: {url}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Date
        date = "Unknown date"
        time_tag = soup.find("time", class_="b-singlepost-author-date") or soup.find("abbr", class_="datetime") or soup.find("time")
        if time_tag:
            date_parts = time_tag.find_all('a')
            if len(date_parts) >= 3:
                year = date_parts[0].text.strip()
                month = date_parts[1].text.strip().zfill(2)
                day = date_parts[2].text.strip().zfill(2)
                time_text = time_tag.text.split()[-1]
                try:
                    dt = datetime.strptime(f"{year}-{month}-{day} {time_text}", "%Y-%m-%d %H:%M:%S")
                    date = dt.strftime("%Y-%m-%d %H:%M")
                except ValueError:
                    pass
            else:
                date = time_tag.text.strip()

        # Title
        title = "No Title"
        title_tag = soup.find("h1", class_="entry-title") or soup.find("h1") or soup.find("title")
        if title_tag:
            title = title_tag.text.split(':')[0].strip()

        # Tags
        tags = []
        share_button = soup.find('a', class_='b-controls-share')
        if share_button and share_button.has_attr('data-hashtags'):
            tags = [tag.strip().lower().replace(' ', '') for tag in share_button['data-hashtags'].split(',') if tag.strip()]
        else:
            tags_section = soup.find("ul", class_="ljtags-list") or soup.find("ul", class_="asset-tags-list")
            if tags_section:
                tags = [a.text.strip().lower().replace(' ', '') for a in tags_section.find_all("a")]

        # Body
        body_tag = (
            soup.find("article", class_="b-singlepost-body") or
            soup.find("div", class_="entry-content") or
            soup.find("div", class_="entry-inner") or
            soup.find("div", class_="b-singlepost-bodyentry") or
            soup.find("div", class_="s-body") or
            soup.find("div", class_="post-inner") or
            soup.find("div", class_="entrytext") or
            soup.find("div", class_="asset-content") or
            soup.find("div", id="entry")
        )
        if not body_tag:
            raise ValueError("Post body not found")

        # Remove unwanted sections
        for tag_section in body_tag.find_all(['div', 'ul'], class_=['asset-tags', 'asset-tags-list', 'ljtags-list']):
            tag_section.decompose()

        # Process image links
        for a_tag in body_tag.find_all('a', href=True):
            img = a_tag.find('img')
            if img:
                placeholder_src = img.get('src')
                real_img_url = resolve_redirect(a_tag['href']) if 'livejournal.com' in a_tag['href'] else placeholder_src
                local_path = download_image(real_img_url)
                if local_path:
                    a_tag.replace_with(f"[Image: {local_path}]")
                else:
                    a_tag.decompose()

        # Standalone <img>
        for img in body_tag.find_all('img'):
            img_url = img.get('src')
            if img_url:
                local_path = download_image(img_url)
                if local_path:
                    img.replace_with(f"[Image: {local_path}]")
                else:
                    img.decompose()

        # Cleanup
        for tag in body_tag.find_all(['table', 'style', 'script']):
            tag.decompose()

        for a in body_tag.find_all("a", href=True):
            text = a.text.strip()
            href = a["href"].strip()
            html_link = f'<a href="{href}">{text or href}</a>'
            a.replace_with(html_link)

        for br in body_tag.find_all("br"):
            br.replace_with("\n")

        for b in body_tag.find_all(['b', 'strong']): b.name = 'b'
        for i in body_tag.find_all(['i', 'em']): i.name = 'i'
        for u in body_tag.find_all('u'): u.name = 'u'
        for s in body_tag.find_all(['s', 'strike', 'del']): s.name = 'strike'

        body_text = body_tag.get_text(separator="\n", strip=True)

        formatted_tags = ' '.join([f'#{tag}' for tag in tags]) if tags else 'No tags'
        formatted_post = (
            f"<b>📅 {date}</b>\n"
            f"<i>🏷️ {formatted_tags}</i>\n"
            f"<b>{title}</b>\n"
            f"{body_text}\n"
        )
        return formatted_post

    except Exception as e:
        logging.error(f"Error processing {url}: {e}")
        return f'<b>[Error processing {url}]:</b> {e}'

def process_post_urls(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8') as outfile:
        urls = [line.strip() for line in infile if line.strip()]
        for url in urls:
            post_content = extract_post_data(url)
            outfile.write(post_content + "\n---\n")
            time.sleep(1)

if __name__ == "__main__":
    process_post_urls('post_urls.txt', 'output.txt')

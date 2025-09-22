import os
import re
import time
import requests

# === CONFIGURATION ===

TELEGRAM_BOT_TOKEN = '________________'
TELEGRAM_CHAT_ID = '@________________'
IMAGE_FOLDER = 'lj_images'
MAX_CAPTION_LENGTH = 1024   # Telegram photo caption limit
MAX_TEXT_LENGTH = 4096     # Telegram message text limit

# === FUNCTIONS ===

def split_text(text, limit):
    """Split text into chunks <= limit without breaking words."""
    parts = []
    while len(text) > limit:
        split_pos = text.rfind(' ', 0, limit)
        if split_pos == -1:
            split_pos = limit
        parts.append(text[:split_pos].strip())
        text = text[split_pos:].strip()
    if text:
        parts.append(text)
    return parts

def normalize_text_spacing(text):
    """Preserve structure for metadata and clean body formatting."""
    lines = text.strip().splitlines()

    # Keep first 3 lines (date, tags, title) with newlines
    preserved = lines[:3]
    body = ' '.join(lines[3:])  # Join the rest into a single paragraph

    # Clean extra spaces in body
    body = re.sub(r' {2,}', ' ', body)

    return '\n'.join(preserved + [body]).strip()

def send_photo(image_path, caption):
    """Send image with HTML caption, retrying if rate limited."""
    with open(image_path, 'rb') as photo:
        while True:
            response = requests.post(
                f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto',
                data={
                    'chat_id': TELEGRAM_CHAT_ID,
                    'caption': caption,
                    'parse_mode': 'HTML'  # Enable HTML formatting
                },
                files={'photo': photo}
            )
            result = response.json()
            if result.get('ok'):
                print(f"✅ Sent image: {os.path.basename(image_path)}")
                return True
            elif result.get('error_code') == 429:
                retry_after = result.get('parameters', {}).get('retry_after', 10)
                print(f"⏳ Rate limited. Retrying after {retry_after} seconds...")
                time.sleep(retry_after)
                photo.seek(0)
            else:
                print(f"❌ Failed to send photo: {result}")
                return False

def send_text(text):
    """Send HTML-formatted text message, retrying if rate limited."""
    while True:
        response = requests.post(
            f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage',
            data={
                'chat_id': TELEGRAM_CHAT_ID,
                'text': text,
                'parse_mode': 'HTML'  # Enable HTML formatting
            }
        )
        result = response.json()
        if result.get('ok'):
            print("✅ Sent follow-up caption")
            return True
        elif result.get('error_code') == 429:
            retry_after = result.get('parameters', {}).get('retry_after', 10)
            print(f"⏳ Rate limited. Retrying after {retry_after} seconds...")
            time.sleep(retry_after)
        else:
            print(f"❌ Failed to send text: {result}")
            return False

def process_and_send(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        all_posts = f.read()

    posts = [post.strip() for post in all_posts.split('---') if post.strip()]

    for post_num, post in enumerate(posts, 1):
        print(f"\n🔹 Processing post #{post_num}")

        blocks = re.split(r'\[Image:\s*(.*?)\]', post)
        current_text = ""

        for i in range(len(blocks)):
            if i % 2 == 0:
                current_text += '\n' + blocks[i].strip()
            else:
                image_rel_path = blocks[i].strip().replace('\\', os.sep)
                if not image_rel_path.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                    continue

                image_path = os.path.join(os.getcwd(), image_rel_path)
                caption = normalize_text_spacing(current_text.strip()) or "…"

                if not os.path.isfile(image_path):
                    print(f"⚠️ Image file not found: {image_path}")
                    continue

                parts = split_text(caption, MAX_CAPTION_LENGTH)
                for idx, part in enumerate(parts):
                    if idx == 0:
                        print(f"⏳ Sending image: {os.path.basename(image_path)}")
                        success = send_photo(image_path, part)
                    else:
                        print("⏳ Sending follow-up caption...")
                        success = send_text(part)
                    if not success:
                        break

                current_text = ""  # Reset only after image

        # Send any remaining text after all images
        if current_text:
            print("⏳ Sending trailing text block...")
            # If there were no images at all in the post, use the longer text limit
            used_text_limit = MAX_TEXT_LENGTH if post.count('[Image:') == 0 else MAX_CAPTION_LENGTH
            for part in split_text(current_text, used_text_limit):
                if not send_text(part):
                    break

# === RUN SCRIPT ===
if __name__ == '__main__':
    process_and_send('output.txt')

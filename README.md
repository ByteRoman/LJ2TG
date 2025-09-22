# LJ2TG

**Automate LiveJournal → Telegram content transfer**

**LJ2TG** is a Python-based tool that allows you to transfer the content of a LiveJournal (LJ) blog to a Telegram channel, preserving text, images, and formatting. It is designed with freedom of speech in mind: many LJ bloggers face censorship or deletion of their blogs, and this tool helps archive and share their content in a safe, decentralized way.

> ⚠️ **Disclaimer:** Always obtain permission from the blog owner before scraping their content. Respect copyright and intellectual property rights.

---

## Features

* **Flexible URL scraping**: Two scripts (`get_urls1.py` and `get_urls2.py`) cover different LJ blog designs. Extract all post URLs for any time range.
* **Post scraping with images**: `lj-scrapper.py` fetches posts, extracts HTML-formatted text, downloads images, and outputs `output.txt` and `lj_images/`.
* **Telegram posting**: `tg-poster-html.py` posts your content to a Telegram channel via a bot, handling large posts and multiple images automatically.
* **Preserves formatting**: Keeps bold, italic, underline, and strike-through styles; converts images into Telegram captions.
* **Rate-limit friendly**: Includes delays and retry mechanisms to avoid being blocked by servers or Telegram API.

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/LJ2TG.git
cd LJ2TG
```

2. Install required Python packages:

```bash
pip install requests beautifulsoup4
```

3. Prepare a Telegram bot and get your bot token and the channel ID (or `@channelusername`).

---

## Usage

### Step 1: Scrape post URLs

Depending on the blog design, run one of the following:

```bash
python get_urls1.py
# or
python get_urls2.py
```

* Add the LJ blog URL in the script where indicated.
* Specify the date range for scraping.
* Output: `post_urls.txt`

---

### Step 2: Scrape posts and images

```bash
python lj-scrapper.py
```

* Reads `post_urls.txt`
* Downloads images to `lj_images/`
* Outputs formatted posts to `output.txt`

---

### Step 3: Post to Telegram

```bash
python tg-poster-html.py
```

* Add your `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in the script.
* The script will post all posts from `output.txt` to your Telegram channel.
* Images are sent with captions; long text is split automatically.

---

## Notes & Tips

* Make sure `post_urls.txt` is complete and accurate before scraping.
* Ensure your Telegram bot has permission to post in the target channel.
* Use rate limits responsibly to avoid IP blocks or server bans.
* Two URL scraping scripts cover most LJ blog designs; for custom layouts, manual modifications may be needed.
* Logs are printed to console to track progress.

---

## Structure

```
LJ2TG/
├── get_urls1.py         # Scrape LJ post URLs (type 1 blog layout)
├── get_urls2.py         # Scrape LJ post URLs (type 2 blog layout)
├── lj-scrapper.py       # Scrape posts and images from URLs
├── tg-poster-html.py    # Post scraped content to Telegram
├── post_urls.txt        # List of scraped LJ post URLs
├── output.txt           # Scraped posts in HTML/text format
├── lj_images/           # Folder with downloaded images
└── README.md
```

---

## Legal & Ethical Disclaimer

* **Do not scrape content without permission.**
* **Respect copyright and LJ terms of service.**
* This project is intended for archival, preservation, and personal educational use.
* The author is not responsible for misuse of this software.

---

## License

[MIT License](LICENSE) – free to use, modify, and share, respecting the legal disclaimer above.

---

## Acknowledgments

This bot was developed using a combination of human effort and **AI assistance via ChatGPT**.
Some of the code was refined or generated with help from OpenAI tools.
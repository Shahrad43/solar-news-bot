import os
import requests
from bs4 import BeautifulSoup
import datetime

BOT_TOKEN = os.environ['BOT_TOKEN']
USER_ID = int(os.environ['USER_ID'])

SENT_LINKS_FILE = 'sent_links.txt'

KEYWORDS = ['برق', 'نیروی خورشیدی', 'انرژی خورشیدی',
            'برق خورشیدی', 'سولار', 'خورشیدی']

SITES = {
    'ایرنا': 'https://www.irna.ir/service/economy/energy',
    'ایسنا': 'https://www.isna.ir/service/Economy/Energy',
    'تسنیم': 'https://www.tasnimnews.com/fa/service/1/اقتصادی/انرژی',
    'مهر': 'https://www.mehrnews.com/service/economy/energy',
    'فارس': 'https://www.farsnews.ir/news/service/economy/energy',
    'باشگاه خبرنگاران جوان': 'https://www.yjc.ir/fa/services/11'
}


def load_sent_links():
    if not os.path.exists(SENT_LINKS_FILE):
        return set()
    with open(SENT_LINKS_FILE, 'r', encoding='utf-8') as f:
        return set(line.strip() for line in f)


def save_sent_link(link):
    with open(SENT_LINKS_FILE, 'a', encoding='utf-8') as f:
        f.write(link + '\n')


def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        'chat_id': USER_ID,
        'text': text,
        'parse_mode': 'HTML'
    }
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"❌ خطا در ارسال پیام تلگرام: {e}")


def fetch_news(site_name, url, sent_links):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        articles = soup.find_all('a')
        found_articles = []

        for link in articles:
            text = link.get_text().strip()
            href = link.get('href')

            if not href:
                continue

            if not href.startswith('http'):
                href = url.split('/service')[0] + href

            if href in sent_links:
                continue

            if any(keyword in text for keyword in KEYWORDS):
                found_articles.append(
                    {'سایت': site_name, 'عنوان': text, 'لینک': href})
                save_sent_link(href)

        return found_articles
    except Exception as e:
        print(f"❌ خطا در پردازش {site_name}: {e}")
        return []


def run_once():
    print(f"\n🕒 اجرا در: {datetime.datetime.now()}")
    sent_links = load_sent_links()
    all_results = []

    for name, url in SITES.items():
        news = fetch_news(name, url, sent_links)
        all_results.extend(news)

    if all_results:
        message = "<b>📢 اخبار جدید مربوط به برق و خورشیدی:</b>\n"
        for news in all_results:
            message += f"\n🔹 <b>{news['سایت']}</b>\n<a href=\"{news['لینک']}\">{news['عنوان']}</a>\n"
        send_telegram_message(message)
    else:
        print("📭 خبری جدید پیدا نشد.")


run_once()

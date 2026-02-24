import requests
from bs4 import BeautifulSoup
import time
from diskcache import Cache


class PriceCache:
    def __init__(self, cache_path='./cache_folder'):
        self.cache = Cache(cache_path)
        self.cache_duration = 300

    def get_cached_price(self, key):
        if key in self.cache and (time.time() - self.cache[f'{key}_timestamp'] < self.cache_duration):
            return self.cache[key]
        return None

    def set_cached_price(self, key, price):
        self.cache[key] = price
        self.cache[f'{key}_timestamp'] = time.time()

    def clear_cache(self):
        self.cache.clear()


class PriceFetcher:
    def __init__(self):
        self.headers = {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/91.0.4472.124 Safari/537.36'
            )
        }
        self.price_cache = PriceCache()
        self.currencies = {
            'دلار': '💵',
            'یورو': '💶',
            'درهم امارات': '🇦🇪',
            'پوند انگلیس': '💷',
            'لیر ترکیه': '🇹🇷',
            'فرانک سوئیس': '🇨🇭',
            'یوان چین': '🇨🇳',
            'ین ژاپن': '🇯🇵'
        }

    def get_dollar_price(self):
        cached_price = self.price_cache.get_cached_price('dollar_price')
        if cached_price:
            return cached_price

        url = "https://www.tgju.org/profile/price_dollar_rl"
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            price_tag = soup.find('span', class_='price', attrs={'data-col': 'info.last_trade.PDrCotVal'})
            if not price_tag:
                price_tag = soup.find('span', class_='value')

            if price_tag:
                price_text = price_tag.text.strip()
                clean_price = price_text.replace(',', '')
                if clean_price.isdigit():
                    price_number = int(clean_price)
                    self.price_cache.set_cached_price('dollar_price', price_number)
                    return price_number
                else:
                    print(f"اخطار: متن غیرعددی: {price_text}")
                    return None
            else:
                print("خطا: تگ قیمت پیدا نشد")
                return None

        except requests.exceptions.Timeout:
            print("خطا: زمان درخواست به پایان رسید")
            return None
        except requests.exceptions.RequestException as e:
            print(f"خطا در ارتباط با سایت: {e}")
            return None
        except Exception as e:
            print(f"خطای ناشناخته: {e}")
            return None

    def get_coin_price(self):
        cached_price = self.price_cache.get_cached_price('coin_price')
        if cached_price:
            return cached_price

        url = "https://www.tgju.org/profile/sekee"
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            coin_tag = soup.find('span', attrs={'data-col': 'info.last_trade.PDrCotVal'})
            if coin_tag:
                price_text = coin_tag.text.strip().replace(',', '')
                if price_text.isdigit():
                    price_number = int(price_text)
                    self.price_cache.set_cached_price('coin_price', price_number)
                    return price_number
                else:
                    print(f"اخطار: متن غیرعددی برای سکه: {price_text}")
                    return None

            return None

        except Exception as e:
            print(f"خطا در دریافت قیمت سکه: {e}")
            return None

    def get_all_currencies_prices(self):
        url = "https://www.tgju.org/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            all_prices = {}
            
            tables = soup.find_all('table')
            if len(tables) > 14:
                table = tables[14]
                rows = table.find_all('tr')
                
                for row in rows[1:]:
                    th = row.find('th')
                    cells = row.find_all('td')
                    
                    if th and len(cells) >= 1:
                        currency_name = th.get_text(strip=True)
                        
                        if currency_name in self.currencies:
                            price_text = cells[0].get_text(strip=True)
                            clean_price = price_text.replace(',', '').strip()
                            
                            if clean_price and clean_price.isdigit():
                                try:
                                    price_number = int(clean_price)
                                    all_prices[currency_name] = price_number
                                except ValueError:
                                    all_prices[currency_name] = None

            if not all_prices:
                all_prices = {currency: None for currency in self.currencies.keys()}
            else:
                for currency in self.currencies.keys():
                    if currency not in all_prices:
                        all_prices[currency] = None
                
            return all_prices

        except Exception as e:
            print(f"خطا در دریافت تمام ارزها: {e}")
            return {currency: None for currency in self.currencies.keys()}

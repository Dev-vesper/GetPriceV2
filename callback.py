import telebot
from utils import PriceFetcher


class CallbackHandlers:
    def __init__(self, bot):
        self.bot = bot
        self.price_fetcher = PriceFetcher()
        self.register_callbacks()

    def register_callbacks(self):
        self.bot.callback_query_handler(func=lambda call: call.data in ['get_dollar_price', 'get_coin_price', 'get_all_currencies', 'help'])(self.handle_callback)

    def handle_callback(self, call):
        if call.data == 'get_dollar_price':
            self.handle_dollar_price(call)
        elif call.data == 'get_coin_price':
            self.handle_coin_price(call)
        elif call.data == 'get_all_currencies':
            self.handle_all_currencies(call)
        elif call.data == 'help':
            self.handle_help(call)

    def handle_dollar_price(self, call):
        price = self.price_fetcher.get_dollar_price()
        if price:
            self.bot.answer_callback_query(call.id, text="✅ قیمت دریافت شد!", show_alert=False)
            self.bot.send_message(call.message.chat.id, f"💵 قیمت لحظه‌ای دلار: `{price:,}` ریال", parse_mode='Markdown')
        else:
            self.bot.answer_callback_query(call.id, text="❗️دریافت قیمت ناموفق!", show_alert=True)
            self.bot.send_message(call.message.chat.id, "متاسفم، دریافت قیمت اکنون ممکن نیست.", parse_mode='Markdown')

    def handle_coin_price(self, call):
        price = self.price_fetcher.get_coin_price()
        if price:
            self.bot.answer_callback_query(call.id, text="✅ قیمت دریافت شد!", show_alert=False)
            self.bot.send_message(call.message.chat.id, f"🥇 قیمت لحظه‌ای سکه امامی: `{price:,}` ریال", parse_mode='Markdown')
        else:
            self.bot.answer_callback_query(call.id, text="❗️دریافت قیمت ناموفق!", show_alert=True)
            self.bot.send_message(call.message.chat.id, "متاسفم، دریافت قیمت سکه اکنون ممکن نیست.", parse_mode='Markdown')

    def handle_all_currencies(self, call):
        try:
            all_prices = self.price_fetcher.get_all_currencies_prices()
            self.bot.answer_callback_query(call.id, text="✅ دریافت شد", show_alert=False)
            
            message_text = "💱 قیمت ارزهای مختلف:\n\n"
            success_count = 0
            
            for currency_name, emoji in self.price_fetcher.currencies.items():
                price = all_prices.get(currency_name)
                if price:
                    message_text += f"{emoji} {currency_name}: `{price:,}` ریال\n"
                    success_count += 1
                else:
                    message_text += f"{emoji} {currency_name}: ❌\n"
            
            message_text += f"\n✅ {success_count}/{len(self.price_fetcher.currencies)} ارز دریافت شد"
            self.bot.send_message(call.message.chat.id, message_text, parse_mode='Markdown')
        except Exception as e:
            print(f"خطا در دریافت تمام ارزها: {e}")
            self.bot.send_message(call.message.chat.id, "❌ خطایی در دریافت قیمت‌ها رخ داد.", parse_mode='Markdown')

    def handle_help(self, call):
        self.bot.answer_callback_query(call.id, text="✅ راهنما", show_alert=False)
        help_text = (
            "📚 راهنمای استفاده:\n\n"
            "💵 دریافت قیمت دلار - قیمت لحظه‌ای دلار آمریکا\n"
            "🥇 دریافت قیمت سکه - قیمت سکه امامی\n"
            "🌍 تمام ارزها - قیمت تمام ارزهای بین‌المللی\n"
            "❓ راهنما - نمایش این پیام\n\n"
            "قیمت‌ها هر 5 دقیقه به‌روز می‌شوند."
        )
        self.bot.send_message(call.message.chat.id, help_text, parse_mode='Markdown')

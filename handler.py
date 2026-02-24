import telebot
from telebot import types


class MessageHandlers:
    def __init__(self, bot):
        self.bot = bot
        self.register_handlers()

    def register_handlers(self):
        self.bot.message_handler(commands=['start'])(self.send_welcome)

    def send_welcome(self, message):
        markup = types.InlineKeyboardMarkup()
        price_btn = types.InlineKeyboardButton('💵 دریافت قیمت دلار', callback_data='get_dollar_price')
        coin_btn = types.InlineKeyboardButton('🥇 دریافت قیمت سکه امامی', callback_data='get_coin_price')
        all_currencies_btn = types.InlineKeyboardButton('🌍 تمام ارزها', callback_data='get_all_currencies')
        help_btn = types.InlineKeyboardButton('❓ راهنما', callback_data='help')
        markup.row(price_btn)
        markup.row(coin_btn)
        markup.row(all_currencies_btn)
        markup.row(help_btn)

        welcome_msg = (
            "سلام! 👋\n"
            "به ربات دریافت قیمت دلار و سکه خوش آمدید.\n"
            "برای مشاهده قیمت لحظه‌ای ارزها روی دکمه‌های زیر بزنید یا از راهنما استفاده کنید."
        )
        self.bot.send_message(message.chat.id, welcome_msg, reply_markup=markup, parse_mode='Markdown')

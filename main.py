import telebot
from handler import MessageHandlers
from callback import CallbackHandlers


class BotApp:
    def __init__(self, token):
        self.token = token
        self.bot = telebot.TeleBot(token)
        self.message_handlers = None
        self.callback_handlers = None

    def initialize(self):
        self.message_handlers = MessageHandlers(self.bot)
        self.callback_handlers = CallbackHandlers(self.bot)

    def start(self):
        print("ربات تلگرام فعال شد...")
        self.bot.infinity_polling()

    def run(self):
        self.initialize()
        self.start()


if __name__ == "__main__":
    TOKEN = 'توکنت رو اینجا بزار'
    app = BotApp(TOKEN)
    app.run()

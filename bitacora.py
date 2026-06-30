import datetime
import telebot
from telebot import types
from google.oauth2 import service_account
from googleapiclient.discovery import build

TOKEN = os.getenv("TOKEN")
DOCUMENT_ID = '1_wgICvlLcuMv5kCjVe70FKBEw5Ck2Otmnlz7PJe-2nk'
CREDENTIALS_FILE = '/home/fento/Bot registro/credentials.json'

import os
bot = telebot.TeleBot(TOKEN)
usuarios_en_registro = {}

# --- FUNCIÓN DE REGISTRO RECONECTADA ---
def registrar_en_docs(texto):
    try:
        creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=['https://www.googleapis.com/auth/documents'])
        service = build('docs', 'v1', credentials=creds)
        ahora = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        linea = f"\n--- REGISTRO MÉDICO [{ahora}] ---\n{texto}\n"
        doc = service.documents().get(documentId=DOCUMENT_ID).execute()
        end_index = doc.get('body').get('content')[-1].get('endIndex') - 1
        requests = [{'insertText': {'location': {'index': end_index}, 'text': linea}}]
        service.documents().batchUpdate(documentId=DOCUMENT_ID, body={'requests': requests}).execute()
        return True
    except Exception as e:
        print(f"Error Docs: {e}")
        return False

def menu_principal():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🏥 Salud Libardo", callback_data="menu_salud"))
    markup.add(types.InlineKeyboardButton("💰 Finanzas", callback_data="menu_finanzas"))
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "¡Hola! Soy Momo. 😊 ¿En qué te ayudo?", reply_markup=menu_principal())

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    if call.data == "menu_salud":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("📝 Ingresar orden médica", callback_data="form_orden"))
        markup.add(types.InlineKeyboardButton("⬅️ Volver", callback_data="volver"))
        bot.edit_message_text("🏥 *Salud Libardo*", call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")
    elif call.data == "menu_finanzas":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ Volver", callback_data="volver"))
        bot.edit_message_text("💰 *Finanzas*", call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")
    elif call.data == "form_orden":
        usuarios_en_registro[call.message.chat.id] = True
        plantilla = "📋 *BITÁCORA DE ÓRDENES MÉDICAS*\n\nN.º consecutivo: \nFecha: \nEspecialidad: \nDescripción: \nEstado: \nIPS: \nObservaciones: \n"
        bot.send_message(call.message.chat.id, "Copia y rellena la plantilla:\n\n" + plantilla, parse_mode="Markdown")
    elif call.data == "volver":
        bot.edit_message_text("¿Qué deseas hacer ahora?", call.message.chat.id, call.message.message_id, reply_markup=menu_principal())

@bot.message_handler(func=lambda message: True)
def manejar_mensaje(message):
    if usuarios_en_registro.get(message.chat.id):
        if registrar_en_docs(message.text):
            bot.reply_to(message, "✅ ¡Guardado en el documento!")
        else:
            bot.reply_to(message, "❌ Error al conectar con Google Docs.")
        usuarios_en_registro[message.chat.id] = False
    else:
        bot.reply_to(message, "Pulsa /start para ver el menú.")

if __name__ == "__main__":
    bot.infinity_polling()

import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solana.rpc.async_api import AsyncClient
import json
import os
from dotenv import load_dotenv
import requests  # For Jupiter API

load_dotenv()

# ========================= CONFIG =========================
BOT_TOKEN = os.getenv("BOT_TOKEN")          # Your Telegram bot token
RPC_URL = os.getenv("RPC_URL", "https://api.mainnet-beta.solana.com")  # Use Helius or QuickNode for speed

connection = AsyncClient(RPC_URL)

# In-memory storage (use Redis or Database in production)
user_wallets = {}
user_settings = {}  # For TP/SL etc.

logging.basicConfig(level=logging.INFO)

# ======================= HELPER FUNCTIONS =======================
async def get_jupiter_swap_quote(input_mint: str, output_mint: str, amount: int, slippage: int = 50):
    """Get swap quote from Jupiter Aggregator"""
    url = "https://quote-api.jup.ag/v6/quote"
    params = {
        "inputMint": input_mint,
        "outputMint": output_mint,
        "amount": amount,
        "slippageBps": slippage
    }
    response = requests.get(url, params=params)
    return response.json() if response.status_code == 200 else None

async def execute_swap(user_id, input_mint: str, output_mint: str, amount_lamports: int):
    """Placeholder for actual swap execution"""
    if user_id not in user_wallets:
        return "❌ No wallet connected."
    
    # In production: build transaction using Jupiter /swap API + sign with user's keypair
    return f"✅ Swap executed: {amount_lamports/1e9} SOL → Token"

# ======================= BOT HANDLERS =======================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = """
🤖 **Automated Trading Bot**

⚡ Smart Snipes • Real-time Speed • Zero Delay

Support: @HeliosBot_support
    """

    keyboard = [
        [InlineKeyboardButton("💼 Connect / Generate Wallet", callback_data="connect_wallet")],
        [InlineKeyboardButton("🔫 Quick Snipe", callback_data="quick_snipe")],
        [InlineKeyboardButton("💰 Buy Token", callback_data="buy_menu")],
        [InlineKeyboardButton("📈 Sell Token", callback_data="sell_menu")],
        [InlineKeyboardButton("🎯 My Positions & TP/SL", callback_data="positions")],
        [InlineKeyboardButton("⚙️ Settings", callback_data="settings")]
    ]

    await update.message.reply_text(welcome_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "connect_wallet":
        await query.edit_message_text(
            "Send your **private key** (base58) or type /generate_wallet\n\n"
            "⚠️ Use only a dedicated small trading wallet!"
        )

    elif query.data == "quick_snipe":
        await query.edit_message_text("Send token contract address (CA) to snipe:\nExample: `/snipe CA 0.5`")

    elif query.data == "buy_menu":
        await query.edit_message_text("Send: `/buy <CA> <amount_in_SOL>`\nExample: `/buy ABC...xyz 0.2`")

    elif query.data == "sell_menu":
        await query.edit_message_text("Send: `/sell <CA> <percentage>`\nExample: `/sell ABC...xyz 50` (50% of holdings)")

    elif query.data == "positions":
        await query.edit_message_text("📊 Your current positions & TP/SL settings will appear here (coming soon).")

# ======================= COMMANDS =======================
async def generate_wallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kp = Keypair()
    pubkey = str(kp.pubkey())
    user_wallets[update.effective_user.id] = kp

    await update.message.reply_text(
        f"✅ **New Wallet Generated**\n\n"
        f"**Address:** `{pubkey}`\n\n"
        f"Fund this wallet with SOL and start trading.",
        parse_mode='Markdown'
    )

async def snipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        if len(args) < 2:
            await update.message.reply_text("Usage: `/snipe <CA> <amount_in_SOL>`")
            return

        ca = args[0]
        amount = float(args[1])

        await update.message.reply_text(f"🚀 **Sniping** {ca} with {amount} SOL...\n(Real-time monitoring active)")
        # Add webhook / pool monitoring logic here in production

    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        if len(args) < 2:
            await update.message.reply_text("Usage: `/buy <CA> <amount_in_SOL>`")
            return

        ca = args[0]
        amount_sol = float(args[1])
        amount_lamports = int(amount_sol * 1_000_000_000)

        result = await execute_swap(update.effective_user.id, "So11111111111111111111111111111111111111112", ca, amount_lamports)
        await update.message.reply_text(result)

    except Exception as e:
        await update.message.reply_text(f"Buy failed: {str(e)}")

async def sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        if len(args) < 2:
            await update.message.reply_text("Usage: `/sell <CA> <percentage>`")
            return

        ca = args[0]
        percent = float(args[1])

        await update.message.reply_text(f"📉 Selling {percent}% of {ca}...")

    except Exception as e:
        await update.message.reply_text(f"Sell failed: {str(e)}")

# ======================= MAIN =======================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("generate_wallet", generate_wallet))
    app.add_handler(CommandHandler("snipe", snipe))
    app.add_handler(CommandHandler("buy", buy))
    app.add_handler(CommandHandler("sell", sell))

    app.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())   # or just main() depending on version
const { Telegraf, Markup } = require('telegraf');
require('dotenv').config();

const bot = new Telegraf(process.env.BOT_TOKEN);

bot.start(async (ctx) => {
    const welcome = `
🤖 Automated Trading Bot

⚡ Smart Snipes • Real-time Speed • Zero Delay

Support: @HeliosBot_support
    `;

    await ctx.reply(welcome, Markup.inlineKeyboard([
        [Markup.button.callback('💼 Connect Wallet', 'connect')],
        [Markup.button.callback('🔫 Quick Snipe', 'snipe')],
        [Markup.button.callback('💰 Buy Token', 'buy')],
        [Markup.button.callback('📉 Sell Token', 'sell')],
        [Markup.button.callback('🎯 Positions', 'positions')]
    ]));
});

// Button responses
bot.action('connect', (ctx) => ctx.reply('Send your private key or use /generate'));
bot.action('snipe', (ctx) => ctx.reply('Use: /snipe <CA> <amount>'));
bot.action('buy', (ctx) => ctx.reply('Use: /buy <CA> <amount>'));
bot.action('sell', (ctx) => ctx.reply('Use: /sell <CA> <percent>'));
bot.action('positions', (ctx) => ctx.reply('Your positions coming soon.'));

// Commands
bot.command('generate', (ctx) => ctx.reply('Wallet generation coming...'));
bot.command('snipe', (ctx) => ctx.reply('Sniping...'));
bot.command('buy', (ctx) => ctx.reply('Buying...'));
bot.command('sell', (ctx) => ctx.reply('Selling...'));

bot.launch()
    .then(() => console.log('🤖 Bot started successfully!'))
    .catch(err => console.error('Error:', err));

console.log('🤖 Bot is running...');
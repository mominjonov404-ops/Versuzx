# Shaxsiy Telegram AI Bot

Claude AI bilan ishlovchi shaxsiy Telegram bot.

## GitHub ga joylash

```bash
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/SIZNING_USERNAME/REPO_NOMI.git
git push -u origin main
```

## Render.com da deploy qilish

1. [render.com](https://render.com) ga kiring
2. **New** → **Blueprint** bosing
3. GitHub repo ni ulang
4. Environment Variables ga qo'shing:
   - `TELEGRAM_TOKEN` — BotFather dan olgan token
   - `ANTHROPIC_API_KEY` — console.anthropic.com dan olgan kalit
5. **Apply** bosing — bot ishga tushadi

## Bot buyruqlari

- `/start` — botni boshlash
- `/reset` — suhbat tarixini tozalash

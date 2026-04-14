import asyncio, base64
from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from config settings import API_ID, API_HASH, BOT_TOKEN, DB_CHANNEL_ID, BOT_USERNAME

app = Client("MyFileStoreBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

user_data = {}

# Step 1 — batch start
@app.on_message(filters.command("batch") & filters.private)
async def start_batch(client, message):
    user_data[message.chat.id] = {}
    await message.reply_text("🔰 Pehli file ka link bhejo ya forward karo (DB Channel se)...")

# Step 2 — handle first & last links
@app.on_message(filters.private & ~filters.command(["start", "batch"]))
async def handle_links(client, message):
    user_id = message.chat.id
    if user_id not in user_data:
        return

    if "first" not in user_data[user_id]:
        user_data[user_id]["first"] = message.text
        await message.reply_text("👉 Ab last file ka link bhejo (DB Channel se)...")
    else:
        user_data[user_id]["last"] = message.text
        first_link = user_data[user_id]["first"]
        last_link = user_data[user_id]["last"]

        try:
            first_id = int(first_link.split("/")[-1])
            last_id = int(last_link.split("/")[-1])
            if first_id > last_id:
                first_id, last_id = last_id, first_id

            # encode link data
            raw_data = f"get-{first_id}-{last_id}"
            encoded = base64.urlsafe_b64encode(raw_data.encode()).decode()
            share_link = f"https://t.me/{BOT_USERNAME}?start={encoded}"

            await message.reply_text(
                f"✅ Files ready ho gayi!\n\n🔗 **Your Share Link:** {share_link}\n\n"
                "Link par click karne se aapko sab files bot me milengi."
            )
            del user_data[user_id]

        except Exception as e:
            await message.reply_text(f"Error: {e}")

# Step 3 — link click handler
@app.on_message(filters.command("start") & filters.private)
async def send_files(client, message):
    try:
        if len(message.command) == 1:
            return await message.reply_text("👋 Welcome! Use /batch to create shareable file links.")

        data = message.command[1]
        decoded = base64.urlsafe_b64decode(data.encode()).decode()
        if not decoded.startswith("get-"):
            return await message.reply_text("❌ Invalid link!")

        _, first_id, last_id = decoded.split("-")
        first_id, last_id = int(first_id), int(last_id)
        if first_id > last_id:
            first_id, last_id = last_id, first_id

        sent_msgs = []
        for msg_id in range(first_id, last_id + 1):
            try:
                m = await client.get_messages(DB_CHANNEL_ID, msg_id)
                if m.media:
                    sent = await m.copy(message.chat.id)
                    sent_msgs.append(sent)
            except FloodWait as e:
                await asyncio.sleep(e.value)
            except:
                continue

        if not sent_msgs:
            return await message.reply_text("Koi media files nahi mili. Links check karo!")

        await message.reply_text(
            "‼️ Forward the Files to Saved Messages or somewhere else before Downloading it.\n"
            "It will get Delete after 10 minutes.‼️"
        )

        await asyncio.sleep(600)
        for sm in sent_msgs:
            try:
                await sm.delete()
            except:
                pass

    except Exception as e:
        await message.reply_text(f"Error: {e}")

app.run()

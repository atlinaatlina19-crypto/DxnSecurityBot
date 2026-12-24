import os
import discord
from discord import app_commands
from discord.ext import commands
from flask import Flask
from threading import Thread

# ==================== سيرفر Flask لإبقاء البوت شغالاً 24/7 ====================
app = Flask(__name__)

@app.route("/")
def home():
    return "==> Your service is live 🚀"

def run_flask():
    app.run(host="0.0.0.0", port=10000)

def keep_alive():
    Thread(target=run_flask, daemon=True).start()

# ==================== إعدادات البوت ====================
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.voice_states = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

TICKET_CATEGORY_NAME = "Tickets"
STAFF_ROLE_ID = None  # اختياري: حط ID رتبة الإدارة هنا كرقم، أو اتركه None

# ==================== نظام التذاكر (Persistent Views) ====================
class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="إغلاق التذكرة", style=discord.ButtonStyle.danger, custom_id="dxn_close_ticket_btn")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = interaction.channel
        if not isinstance(channel, discord.TextChannel) or not channel.name.startswith("ticket-"):
            await interaction.response.send_message("هذا الزر يعمل داخل رومات التذاكر فقط.", ephemeral=True)
            return

        await interaction.response.send_message("جاري إغلاق التذكرة...", ephemeral=True)
        await channel.delete(reason=f"Closed by {interaction.user}")

class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="فتح تذكرة", style=discord.ButtonStyle.primary, custom_id="dxn_open_ticket_btn")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        if guild is None or not isinstance(interaction.user, discord.Member):
            return

        safe_name = f"ticket-{interaction.user.name.lower()}".replace(" ", "-")[:90]
        existing = discord.utils.get(guild.text_channels, name=safe_name)
        if existing:
            await interaction.response.send_message(f"لديك تذكرة مفتوحة بالفعل: {existing.mention}", ephemeral=True)
            return

        category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
        if category is None:
            category = await guild.create_category(TICKET_CATEGORY_NAME)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, read_message_history=True),
        }

        if STAFF_ROLE_ID:
            staff_role = guild.get_role(STAFF_ROLE_ID)
            if staff_role:
                overwrites[staff_role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

        channel = await guild.create_text_channel(name=safe_name, category=category, overwrites=overwrites)

        embed = discord.Embed(
            title="تذكرة دعم جديدة",
            description=f"مرحباً {interaction.user.mention}، اكتب مشكلتك هنا وسيقوم فريق الإدارة بالرد عليك.",
            color=discord.Color.blurple()
        )
        await channel.send(content=interaction.user.mention, embed=embed, view=CloseTicketView())
        await interaction.response.send_message(f"تم فتح تذكرتك: {channel.mention}", ephemeral=True)

# ==================== الأحداث والمزامنة ====================
@bot.event
async def on_ready():
    bot.add_view(TicketPanelView())
    bot.add_view(CloseTicketView())
    print(f"Logged in as {bot.user.name} (ID: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s).")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

# ==================== أوامر الحماية وإدارة السيرفر ====================
@bot.tree.command(name="deletechannels", description="حذف جميع رومات السيرفر")
async def deletechannels(interaction: discord.Interaction):
    await interaction.response.send_message("⚠️ جاري حذف جميع رومات السيرفر...", ephemeral=True)
    if interaction.guild is None:
        return
    try:
        for channel in interaction.guild.channels:
            await channel.delete()
    except Exception as e:
        print(f"Error deleting channels: {e}")

@bot.tree.command(name="deleteroles", description="حذف رتب السيرفر")
async def deleteroles(interaction: discord.Interaction):
    await interaction.response.send_message("⚠️ جاري حذف رتب السيرفر...", ephemeral=True)
    if interaction.guild is None or interaction.guild.me is None:
        return
    try:
        for role in interaction.guild.roles:
            if role != interaction.guild.default_role and role < interaction.guild.me.top_role:
                await role.delete()
    except Exception as e:
        print(f"Error deleting roles: {e}")

# ==================== أمر الصوت ====================
@bot.tree.command(name="join", description="يجعل البوت ينضم إلى الروم الصوتي الخاص بك")
async def join(interaction: discord.Interaction):
    if not isinstance(interaction.user, discord.Member) or not interaction.user.voice or not interaction.user.voice.channel:
        await interaction.response.send_message("يجب أن تكون متصلاً بروم صوتي أولاً لكي أتمكن من الدخول!", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    channel = interaction.user.voice.channel
    try:
        if interaction.guild and interaction.guild.voice_client is not None:
            await interaction.guild.voice_client.move_to(channel)
        else:
            await channel.connect()
        await interaction.followup.send(f"تم الانضمام بنجاح إلى الروم: **{channel.name}** ✅", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"حدث خطأ أثناء محاولة الاتصال بالروم: {e}", ephemeral=True)

# ==================== أمر لوحة التذاكر ====================
@bot.tree.command(name="ticketpanel", description="إرسال لوحة فتح التذاكر في الروم الحالي")
@app_commands.checks.has_permissions(administrator=True)
async def ticketpanel(interaction: discord.Interaction):
    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message("هذا الأمر يعمل داخل الرومات الكتابية فقط.", ephemeral=True)
        return

    embed = discord.Embed(
        title="نظام التذاكر",
        description="اضغط على الزر بالأسفل لفتح تذكرة خاصة مع الإدارة.",
        color=discord.Color.green()
    )
    await interaction.response.send_message("تم إرسال لوحة التذاكر.", ephemeral=True)
    await interaction.channel.send(embed=embed, view=TicketPanelView())

# ==================== تشغيل البوت ====================
if __name__ == "__main__":
    keep_alive()
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("ERROR: DISCORD_TOKEN environment variable not found!")
    else:
        bot.run(token)

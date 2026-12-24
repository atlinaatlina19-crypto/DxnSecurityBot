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
TICKET_CATEGORY_ID = None            # اختياري والأضمن: حط ID الكاتوقوري الموحد هنا كرقم
STAFF_ROLE_NAME = "Store Team"       # اسم رتبة الفريق (كخيار احتياطي)
STAFF_ROLE_ID = 1585689945673044109  # ID رتبة Store Team

# إعدادات شكل اللوحة
BRAND_NAME = "Dark Store"
PANEL_BANNER_PATH = ""
PANEL_BANNER_URL = "https://cdn.discordapp.com/attachments/1526247467367137393/1585705336906584064/C66E725D-11F3-450A-9A5A-E1DB0DE0E131.jpg?ex=6b2ea2ad&is=6b2d512d&hm=7208886f96d688fc388e69661fb8000c3530219eb2c28097173b0074addab36c&"
AUTHOR_ICON_URL = None

TICKET_TYPES = {
    "inquiry": {
        "label": "استفسار",
        "emoji": "📩",
        "style": discord.ButtonStyle.primary,
        "custom_id": "dxn_ticket_inquiry",
        "prefix": "inquiry",
        "title": "تذكرة استفسار",
        "desc": "للاستفسارات وطلب المساعدة.",
    },
    "buy": {
        "label": "شراء",
        "emoji": "🛒",
        "style": discord.ButtonStyle.success,
        "custom_id": "dxn_ticket_buy",
        "prefix": "buy",
        "title": "تذكرة شراء",
        "desc": "لطلبات الشراء والاستفسارات المتعلقة بها.",
    },
    "suggest": {
        "label": "اقتراح",
        "emoji": "💡",
        "style": discord.ButtonStyle.secondary,
        "custom_id": "dxn_ticket_suggest",
        "prefix": "suggest",
        "title": "تذكرة اقتراح",
        "desc": "لتقديم الاقتراحات والأفكار.",
    },
    "nitro": {
        "label": "فعالية النيترو",
        "emoji": "💎",
        "style": discord.ButtonStyle.danger,
        "custom_id": "dxn_ticket_nitro",
        "prefix": "nitro",
        "title": "تذكرة فعالية النيترو",
        "desc": "للاستفسارات والمشاركة المتعلقة بفعالية النيترو.",
    },
}

def get_staff_role(guild: discord.Guild) -> discord.Role | None:
    if STAFF_ROLE_ID:
        role = guild.get_role(STAFF_ROLE_ID)
        if role:
            return role
    target = STAFF_ROLE_NAME.strip().lower()
    for role in guild.roles:
        if role.name.strip().lower() == target:
            return role
    return None

def is_store_team(member: discord.Member, guild: discord.Guild) -> bool:
    if member.guild_permissions.administrator:
        return True
    staff_role = get_staff_role(guild)
    return staff_role is not None and staff_role in member.roles

def build_panel_embed(banner_url: str | None = None) -> discord.Embed:
    description = (
        f"**نظام التذاكر | {BRAND_NAME}**\n"
        "مرحباً بك 👋\n"
        "اختر القسم المناسب لفتح تكت الدعم، وسيقوم الفريق المختص بمساعدتك في أقرب وقت.\n\n"
        "📩 **تكت استفسار** — للاستفسارات وطلب المساعدة.\n"
        "🛒 **تكت شراء** — لطلبات الشراء والاستفسارات المتعلقة بها.\n"
        "💡 **تكت اقتراح** — لتقديم الاقتراحات والأفكار.\n"
        "💎 **فعالية النيترو** — للاستفسارات والمشاركة المتعلقة بفعالية النيترو."
    )
    embed = discord.Embed(description=description, color=0x111214)
    if AUTHOR_ICON_URL:
        embed.set_author(name=BRAND_NAME, icon_url=AUTHOR_ICON_URL)
    else:
        embed.set_author(name=BRAND_NAME)
    if banner_url:
        embed.set_image(url=banner_url)
    embed.set_footer(text=f"بوابة الدعم • {BRAND_NAME}")
    return embed

async def get_or_create_ticket_category(guild: discord.Guild) -> discord.CategoryChannel:
    if TICKET_CATEGORY_ID:
        cat = guild.get_channel(TICKET_CATEGORY_ID)
        if isinstance(cat, discord.CategoryChannel):
            return cat

    matching = [
        c for c in guild.categories
        if c.name.strip().lower() == TICKET_CATEGORY_NAME.strip().lower()
    ]
    if matching:
        matching.sort(key=lambda c: c.created_at)
        return matching[0]

    return await guild.create_category(TICKET_CATEGORY_NAME)

# ==================== نظام التذاكر (Persistent Views) ====================
class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="إغلاق التذكرة", style=discord.ButtonStyle.danger, custom_id="dxn_close_ticket_btn")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        channel = interaction.channel
        if guild is None or not isinstance(interaction.user, discord.Member):
            return
        if not isinstance(channel, discord.TextChannel) or not channel.name.startswith("ticket-"):
            await interaction.response.send_message("هذا الزر يعمل داخل رومات التذاكر فقط.", ephemeral=True)
            return

        if not is_store_team(interaction.user, guild):
            await interaction.response.send_message(
                f"غير مسموح لك بإغلاق التذكرة. الإغلاق مخصص لرتبة **{STAFF_ROLE_NAME}** فقط.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message("جاري إغلاق التذكرة...", ephemeral=True)
        await channel.delete(reason=f"Closed by {interaction.user}")

async def create_ticket_channel(interaction: discord.Interaction, ticket_key: str):
    guild = interaction.guild
    if guild is None or not isinstance(interaction.user, discord.Member):
        return

    cfg = TICKET_TYPES[ticket_key]
    clean_user = "".join(ch for ch in interaction.user.name.lower() if ch.isalnum() or ch in "-_") or str(interaction.user.id)
    channel_name = f"ticket-{cfg['prefix']}-{clean_user}"[:95]

    existing = discord.utils.get(guild.text_channels, name=channel_name)
    if existing:
        await interaction.response.send_message(f"لديك تذكرة مفتوحة بالفعل في هذا القسم: {existing.mention}", ephemeral=True)
        return

    category = await get_or_create_ticket_category(guild)
    staff_role = get_staff_role(guild)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
        guild.me: discord.PermissionOverwrite(view_

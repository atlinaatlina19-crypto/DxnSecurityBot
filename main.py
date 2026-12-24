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
TICKET_CATEGORY_ID = 1585770700214509648  # ID الكاتوقوري الموحد للتذاكر
STAFF_ROLE_NAME = "Store Team"            # اسم رتبة الفريق (كخيار احتياطي)
STAFF_ROLE_ID = 1585689945673044109       # ID رتبة Store Team

# إعدادات قسم الأعضاء والباقات
MEMBERS_CHANNEL_ID = 1585777332000522450
TICKET_CHANNEL_ID = None                  # اختياري: حط ID روم فتح التذكرة هنا
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMBERS_BANNER_PATH = os.path.join(BASE_DIR, "members_banner.png")
MEMBERS_BANNER_URL = "https://cdn.discordapp.com/attachments/1549517941668708496/1585783922716053634/50m9wmk.webp?ex=6b2eebdd&is=6b2d9a5d&hm=9097723bfba800822eff21100a3675130929cd44783c49a5acf0fb186fd22f72&"
MEMBERS_DIVIDER = "────────────────────────────"

MEMBERS_PRICING_TEXT = (
    "ارفع مستوى سيرفرك الآن بأفضل خدمات النمو والتفاعل بأسعار لا تُنافس.\n\n"
    "✦ **بـاقـات الأعـضـاء:**\n\n"
    "500 عضو — 15 ر.س\n\n"
    "1000 عضو — 25 ر.س\n\n"
    "500 عضو أونلاين — 30 ر.س\n\n"
    "1000 عضو أونلاين — 40 ر.س\n\n"
    "(ملاحظة: عند تجاوز 1000 عضو يتم إخفاء الأوفلاين)"
)

# إعدادات شكل لوحة التذاكر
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
        try:
            fetched = await bot.fetch_channel(TICKET_CATEGORY_ID)
            if isinstance(fetched, discord.CategoryChannel):
                return fetched
        except Exception as e:
            print(f"Failed to fetch ticket category {TICKET_CATEGORY_ID}: {e}")

    matching = [
        c for c in guild.categories
        if c.name.strip().lower() == TICKET_CATEGORY_NAME.strip().lower()
    ]
    if matching:
        matching.sort(key=lambda c: c.created_at)
        return matching[0]

    return await guild.create_category(TICKET_CATEGORY_NAME)

# ==================== قسم الأعضاء والباقات (Persistent View) ====================
class MembersPricingView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="عرض الأسعار و التفاصيل",
        style=discord.ButtonStyle.secondary,
        custom_id="dxn_members_pricing_btn",
    )
    async def show_pricing(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="الأعـضـاء",
            description=MEMBERS_PRICING_TEXT,
            color=0x111214,
        )
        embed.set_footer(text=f"بوابة الدعم • {BRAND_NAME}")
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def send_members_showcase(channel: discord.TextChannel):
    ticket_ref = f"<#{TICKET_CHANNEL_ID}>" if TICKET_CHANNEL_ID else "فتح-تذكرة"
    header_text = f"للطلب {ticket_ref}\n@everyone x @here"

    header_embed = discord.Embed(description=header_text, color=0x111214)
    file = None
    if MEMBERS_BANNER_PATH and os.path.exists(MEMBERS_BANNER_PATH):
        file = discord.File(MEMBERS_BANNER_PATH, filename="members_banner.png")
        header_embed.set_image(url="attachment://members_banner.png")
    elif MEMBERS_BANNER_URL and not MEMBERS_BANNER_URL.startswith("blob:"):
        header_embed.set_image(url=MEMBERS_BANNER_URL)

    if file:
        await channel.send(
            embed=header_embed,
            file=file,
            allowed_mentions=discord.AllowedMentions(everyone=True),
        )
    else:
        await channel.send(
            embed=header_embed,
            allowed_mentions=discord.AllowedMentions(everyone=True),
        )
    await channel.send(MEMBERS_DIVIDER)

    cta_embed = discord.Embed(description="**باقات النمو والتفاعل الفوري**", color=0x111214)
    await channel.send(embed=cta_embed, view=MembersPricingView())

async def ensure_members_showcase_posted():
    channel = bot.get_channel(MEMBERS_CHANNEL_ID)
    if not isinstance(channel, discord.TextChannel):
        try:
            fetched = await bot.fetch_channel(MEMBERS_CHANNEL_ID)
            channel = fetched if isinstance(fetched, discord.TextChannel) else None
        except Exception as e:
            print(f"Failed to fetch members channel: {e}")
            return

    if channel is None:
        return

    try:
        async for msg in channel.history(limit=20):
            if msg.author == bot.user and msg.components:
                return
    except Exception as e:
        print(f"Failed to check channel history: {e}")

    await send_members_showcase(channel)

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
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, read_message_history=True),
    }

    if staff_role:
        overwrites[staff_role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

    channel = await guild.create_text_channel(name=channel_name, category=category, overwrites=overwrites)

    embed = discord.Embed(
        title=f"{cfg['emoji']} {cfg['title']}",
        description=f"مرحباً {interaction.user.mention}\n{cfg['desc']}\nاكتب تفاصيلك هنا وسيقوم فريق الإدارة بالرد عليك.",
        color=discord.Color.blurple(),
    )

    mention_text = f"{interaction.user.mention} <@&{STAFF_ROLE_ID}>"

    await channel.send(
        content=mention_text,
        embed=embed,
        view=CloseTicketView(),
        allowed_mentions=discord.AllowedMentions(users=True, roles=True),
    )
    await interaction.response.send_message(f"تم فتح تذكرتك: {channel.mention}", ephemeral=True)

class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="استفسار", emoji="📩", style=discord.ButtonStyle.primary, custom_id="dxn_ticket_inquiry")
    async def inquiry_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await create_ticket_channel(interaction, "inquiry")

    @discord.ui.button(label="شراء", emoji="🛒", style=discord.ButtonStyle.success, custom_id="dxn_ticket_buy")
    async def buy_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await create_ticket_channel(interaction, "buy")

    @discord.ui.button(label="اقتراح", emoji="💡", style=discord.ButtonStyle.secondary, custom_id="dxn_ticket_suggest")
    async def suggest_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await create_ticket_channel(interaction, "suggest")

    @discord.ui.button(label="فعالية النيترو", emoji="💎", style=discord.ButtonStyle.danger, custom_id="dxn_ticket_nitro")
    async def nitro_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await create_ticket_channel(interaction, "nitro")

# ==================== الأحداث والمزامنة ====================
@bot.event
async def on_ready():
    bot.add_view(TicketPanelView())
    bot.add_view(CloseTicketView())
    bot.add_view(MembersPricingView())
    print(f"Logged in as {bot.user.name} (ID: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s).")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

    await ensure_members_showcase_posted()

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

    await interaction.response.send_message("تم إرسال لوحة التذاكر.", ephemeral=True)

    if PANEL_BANNER_PATH and os.path.exists(PANEL_BANNER_PATH):
        file = discord.File(PANEL_BANNER_PATH, filename="banner.png")
        embed = build_panel_embed(banner_url="attachment://banner.png")
        await interaction.channel.send(embed=embed, file=file, view=TicketPanelView())
    else:
        embed = build_panel_embed(banner_url=PANEL_BANNER_URL)
        await interaction.channel.send(embed=embed, view=TicketPanelView())

# ==================== أمر إرسال باقات الأعضاء يدوياً ====================
@bot.tree.command(name="sendmembers", description="إرسال لوحة وباقات الأعضاء في الروم الحالي")
@app_commands.checks.has_permissions(administrator=True)
async def sendmembers(interaction: discord.Interaction):
    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message("هذا الأمر يعمل داخل الرومات الكتابية فقط.", ephemeral=True)
        return

    await interaction.response.send_message("تم إرسال قسم الأعضاء والباقات.", ephemeral=True)
    await send_members_showcase(interaction.channel)

# ==================== تشغيل البوت ====================
if __name__ == "__main__":
    keep_alive()
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("ERROR: DISCORD_TOKEN environment variable not found!")
    else:
        bot.run(token)

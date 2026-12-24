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

TICKET_CATEGORY_NAME = "Tickets"
TICKET_CATEGORY_ID = 1585770700214509648  # ID الكاتوقوري الموحد للتذاكر
STAFF_ROLE_NAME = "Store Team"            # اسم رتبة الفريق (كخيار احتياطي)
STAFF_ROLE_ID = 1585689945673044109       # ID رتبة Store Team

# إعدادات قسم الأعضاء والباقات
MEMBERS_CHANNEL_ID = 1585777332000522450
TICKET_CHANNEL_ID = 1585459013649432576   # ID روم فتح التذكرة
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

# إعدادات قسم أفكتات ديسكورد
EFFECTS_CHANNEL_ID = 1585779017154433084
EFFECTS_BANNER_PATH = os.path.join(BASE_DIR, "effects_banner.png")
EFFECTS_BANNER_URL = "https://cdn.discordapp.com/attachments/1549517941668708496/1585794303849136148/zzmh2f4.png?ex=6b2ef588&is=6b2da408&hm=b35c602d193e3ea38e53f3f36a571cb0d0cf27e11b8f45d62f285344d8a8490e&"
EFFECTS_PRICING_TEXT = (
    "أفكتات بروفايل مصممة بعناية لتمنح حسابك مظهراً احترافياً ولمسة فريدة.\n\n"
    "✦ **أفـكـتـات ديسـكـورد:**\n\n"
    "• تأثيرات فخامة، غموض، وتنسيقات عصرية للبروفايل\n"
    "• تسليم سريع ومباشر بعد فتح التذكرة\n\n"
    "للاستفسار عن الأسعار المتوفرة حالياً افتح تذكرة شراء."
)

# إعدادات قسم نيترو قيمنق
NITRO_CHANNEL_ID = 1585777839611977798
NITRO_BANNER_PATH = os.path.join(BASE_DIR, "nitro_banner.png")
NITRO_BANNER_URL = "https://cdn.discordapp.com/attachments/1549517941668708496/1585804513497841737/vmw5456.png?ex=6b2eff0a&is=6b2dad8a&hm=bae8b24b3f49da94dcdba27ea2f28b43d0661b0c475e39ac0bde07e829b0c1fc&"
NITRO_DETAILS_TEXT = (
    "[ ✦ ] لـمـاذا نـيـتـر9 جـيـمـنـ,ج؟\n"
    "احصل على تجربة متكاملة ومثالية، مصممة خصيصاً للأشخاص الذين يبحثون عن التميز، الأداء العالي، والسرعة الفائقة.\n\n"
    "[ ✦ ] الـمـمـيـزات الـرئـيـسـيـة:\n\n"
    "💎 بـث عـالـي الـجـودة: شارك ألعابك بدقة فائقة وبدون أي تقطيع.\n\n"
    "🚀 2 بـوسـت مـجـانـاً: ادعم سيرفرك المفضل بـ 2 بوست لفتح مزايا حصرية للسيرفر.\n\n"
    "📁 رفع ملفات بحجم 500 ميجابايت: شارك الألعاب، الصور، والمشاريع الكبيرة بسهولة.\n\n"
    "⚡ إيـمـوجـي خـاصـة: استخدم إيموجياتك المفضلة في أي سيرفر وفي أي وقت.\n\n"
    "🎭 فـيـديـو بـوضـوح خـارق: مكالمات فيديو بجودة عالية جداً وتفاصيل دقيقة.\n\n"
    "🏷️ شـارة مـمـيـزة: احصل على شارة النيترو الأنيقة بجانب اسمك لتبهر أصدقائك.\n"
    "💸 السعر: 30 ريال فقط."
)

def get_ticket_mention() -> str:
    return f"<#{TICKET_CHANNEL_ID}>" if TICKET_CHANNEL_ID else "فتح-تذكرة"

def build_nitro_cta_text() -> str:
    return (
        f"للطلب {get_ticket_mention()}\n"
        "و لتفاصيل المنتج اضغط الزر الموجود تحت"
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

class DarkStoreBot(commands.Bot):
    async def setup_hook(self):
        self.add_view(TicketPanelView())
        self.add_view(CloseTicketView())
        self.add_view(MembersPricingView())
        self.add_view(EffectsPricingView())
        self.add_view(NitroDetailsView())
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} slash command(s).")
        except Exception as e:
            print(f"Failed to sync commands: {e}")

bot = DarkStoreBot(command_prefix="!", intents=intents)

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
            title="الأ

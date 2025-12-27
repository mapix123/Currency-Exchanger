import discord
from discord import app_commands
from discord.ext import commands

TOKEN = "Bot Token"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# ============================
# USD -> Currency rates
# ============================
RATES = {
    "Argentine Peso": 1450.697293,
    "Australian Dollar": 1.489680,
    "Bahraini Dinar": 0.376000,
    "Botswana Pula": 13.314003,
    "Brazilian Real": 5.520817,
    "British Pound": 0.739791,
    "Bulgarian Lev": 1.657949,
    "Canadian Dollar": 1.367325,
    "Chilean Peso": 903.428656,
    "Chinese Yuan": 7.014310,
    "Colombian Peso": 3757.328743,
    "Czech Koruna": 20.573637,
    "Danish Krone": 6.332107,
    "Emirati Dirham": 3.672500,
    "Euro": 0.847696,
    "Hong Kong Dollar": 7.775776,
    "Hungarian Forint": 330.056581,
    "Icelandic Krona": 125.461735,
    "Indian Rupee": 89.756326,
    "Indonesian Rupiah": 16749.789072,
    "Iranian Rial": 42077.322235,
    "Israeli Shekel": 3.181982,
    "Japanese Yen": 155.894051,
    "Kazakhstani Tenge": 513.776260,
    "Kuwaiti Dinar": 0.307163,
    "Libyan Dinar": 5.406681,
    "Malaysian Ringgit": 4.046136,
    "Mauritian Rupee": 45.948703,
    "Mexican Peso": 17.893262,
    "Nepalese Rupee": 143.677439,
    "New Zealand Dollar": 1.710606,
    "Norwegian Krone": 9.994594,
    "Omani Rial": 0.384806,
    "Pakistani Rupee": 280.117227,
    "Philippine Peso": 58.743315,
    "Polish Zloty": 3.571582,
    "Qatari Riyal": 3.640000,
    "Romanian New Leu": 4.314081,
    "Russian Ruble": 78.728507,
    "Saudi Arabian Riyal": 3.750000,
    "Singapore Dollar": 1.283470,
    "South African Rand": 16.637038,
    "South Korean Won": 1449.303463,
    "Sri Lankan Rupee": 309.443472,
    "Swedish Krona": 9.162175,
    "Swiss Franc": 0.786778,
    "Taiwan New Dollar": 31.407020,
    "Thai Baht": 31.042897,
    "Trinidadian Dollar": 6.796478,
    "Turkish Lira": 42.845764,
}

# ============================
# Currency groups (<=25 each)
# ============================
CURRENCY_GROUPS = {
    "Americas": [
        "Argentine Peso", "Brazilian Real", "Canadian Dollar",
        "Chilean Peso", "Colombian Peso", "Mexican Peso",
        "Trinidadian Dollar"
    ],
    "Europe": [
        "British Pound", "Euro", "Bulgarian Lev", "Czech Koruna",
        "Danish Krone", "Hungarian Forint", "Norwegian Krone",
        "Polish Zloty", "Romanian New Leu", "Russian Ruble",
        "Swedish Krona", "Swiss Franc"
    ],
    "Asia": [
        "Chinese Yuan", "Hong Kong Dollar", "Indian Rupee",
        "Indonesian Rupiah", "Iranian Rial", "Israeli Shekel",
        "Japanese Yen", "Kazakhstani Tenge", "Kuwaiti Dinar",
        "Malaysian Ringgit", "Nepalese Rupee", "Pakistani Rupee",
        "Philippine Peso", "Saudi Arabian Riyal",
        "South Korean Won", "Sri Lankan Rupee",
        "Taiwan New Dollar", "Thai Baht"
    ],
    "Middle East": [
        "Bahraini Dinar", "Emirati Dirham",
        "Omani Rial", "Qatari Riyal"
    ],
    "Africa & Oceania": [
        "Australian Dollar", "Botswana Pula", "Libyan Dinar",
        "Mauritian Rupee", "New Zealand Dollar",
        "South African Rand"
    ]
}

# Store selected currency per user
user_currency = {}

# ============================
# UI Components
# ============================
class RegionSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label=region)
            for region in CURRENCY_GROUPS
        ]
        super().__init__(
            placeholder="Choose a region",
            options=options,
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):
        region = self.values[0]
        await interaction.response.send_message(
            f"🌍 **{region} currencies:**",
            view=CurrencyView(region),
            ephemeral=True
        )

class CurrencySelect(discord.ui.Select):
    def __init__(self, region: str):
        options = [
            discord.SelectOption(label=currency)
            for currency in CURRENCY_GROUPS[region]
        ]
        super().__init__(
            placeholder="Choose a currency",
            options=options,
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):
        currency = self.values[0]
        user_currency[interaction.user.id] = currency

        await interaction.response.send_message(
            f"✅ Selected **{currency}**\nNow use `/exchangecurrency <amount>`",
            ephemeral=True
        )

class RegionView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.add_item(RegionSelect())

class CurrencyView(discord.ui.View):
    def __init__(self, region: str):
        super().__init__(timeout=180)
        self.add_item(CurrencySelect(region))

class OpenPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    @discord.ui.button(label="Open Currency Panel", style=discord.ButtonStyle.green)
    async def open_panel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            "📍 Select a region:",
            view=RegionView(),
            ephemeral=True
        )

# ============================
# Slash commands
# ============================
@bot.tree.command(name="exchange", description="Open the exchange panel")
async def exchange(interaction: discord.Interaction):
    await interaction.response.send_message(
        "💱 Click the button to start:",
        view=OpenPanelView(),
        ephemeral=True
    )

@bot.tree.command(name="exchangecurrency", description="Convert USD to selected currency")
@app_commands.describe(amount="Amount in USD")
async def exchangecurrency(interaction: discord.Interaction, amount: float):
    currency = user_currency.get(interaction.user.id)

    if not currency:
        await interaction.response.send_message(
            "❌ No currency selected. Use `/exchange` first.",
            ephemeral=True
        )
        return

    rate = RATES[currency]
    result = amount * rate

    await interaction.response.send_message(
        f"💵 **{amount:.2f} USD** → **{result:.2f} {currency}**"
    )

# ============================
# Startup
# ============================
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Logged in as {bot.user}")

bot.run('Bot token')

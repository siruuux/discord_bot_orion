import discord
from discord.ext import commands
import asyncio
import os
from config import TOKEN, ORION_CHANNEL_ID


bot = commands.Bot(command_prefix='!', intents=discord.Intents.all())
bot.remove_command("help")

@bot.event
async def on_ready():
    # Ließt alle Cogs in /cogs/ autom.
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            await bot.load_extension(f"cogs.{filename[:-3]}")
    print (f"Bot ist online als {bot.user}")

@bot.command()
@commands.is_owner()
async def reload(ctx, cog: str=None):
    await ctx.message.delete()
    log_channel = bot.get_channel(ORION_CHANNEL_ID)

    if cog is None:
        await log_channel.send(f"❌ Bitte einen Cog angeben! z.B. !reload iss_tracker.")
        return
    
    try:
        await bot.reload_extension(f"cogs.{cog}")
        await log_channel.send(f"🔄️ `{cog}` neu geladen!")
    except (commands.ExtensionNotFound, commands.ExtensionNotLoaded):
        await log_channel.send(f"❌Cog `{cog}` wurde nicht gefunden!")

@bot.command()
@commands.is_owner()
async def load(ctx, cog: str=None):
    await ctx.message.delete()
    log_channel = bot.get_channel(ORION_CHANNEL_ID)

    if cog is None:
        await log_channel.send(f"❌ Bitte einen Cog angeben! z.B. !load iss_tracker.")
        return
    
    try:
        await bot.load_extension(f"cogs.{cog}")
        await log_channel.send(f"🔄️ `{cog}` geladen!")
    except (commands.ExtensionNotFound, commands.ExtensionAlreadyLoaded):
        await log_channel.send(f"❌Cog `{cog}` wurde nicht gefunden oder ist bereits geladen!")


bot.run(TOKEN)
import discord
from discord.ext import commands, tasks
import requests
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import AURORA_CHANNEL_ID

# CHANNEL_ID = 1488320088284200961
KP_THRESHOLD_DE = 5

def get_kp_index():
    response = requests.get("https://services.swpc.noaa.gov/json/planetary_k_index_1m.json", timeout=10)
    data = response.json()
    latest = data [-1]
    return float(latest["kp_index"])

class AuroraCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.notified = False
        self.check_aurora_loop.start()

    def cog_unload(self):
        self.check_aurora_loop.cancel()

    @commands.command(name='aurora')
    async def aurora_command(self, ctx):
        await ctx.message.delete()
        try:
            kp = get_kp_index()
        except Exception as e:
            await ctx.send(f"Fehler: {e}", delete_after=5)
            return
        
        channel = self.bot.get_channel(AURORA_CHANNEL_ID)
        if not channel:
            return
        
        if kp >= KP_THRESHOLD_DE:
            embed = discord.Embed(
                title="🌌 Nordlichter möglich!",
                description=f"Der Kp-Index ist aktuell **{kp}** - Nordlichter könnten in Deutschland zu sehen sein!",
                color=0x9b59b6
            )
            embed.add_field(name="🔭 Kp-Index", value=f"`{kp}`", inline=True)
            embed.add_field(name="📍 Sichtbarkeit", value="Deutschland möglich ab Kp 5", inline=True)
            await channel.send(embed=embed)
        else:
            embed = discord.Embed(
                title="❌ Keine Nordlichter!",
                description=f"Der Kp-Index ist aktuell **{kp}** - Nordlichter sind im Moment nicht zu sehen!",
                color=0x9b59b6
            )
            embed.add_field(name="🔭 Kp-Index", value=f"`{kp}`", inline=True)
            embed.add_field(name="📍 Sichtbarkeit", value="Deutschland möglich ab Kp 5", inline=True)
            await channel.send(embed=embed)

    @tasks.loop(minutes=30)
    async def check_aurora_loop(self):
        try:
            kp = get_kp_index()
        except Exception:
            return

        if kp >= KP_THRESHOLD_DE:
            if not self.notified:
                channel = self.bot.get_channel(AURORA_CHANNEL_ID)
                if channel:
                    embed = discord.Embed(
                        title="🌌 Nordlichter möglich!",
                        description=f"Der Kp-Index ist aktuell **{kp}** - Nordlichter könnten in Deutschland zu sehen sein!",
                        color=0x9b59b6
                    )
                    embed.add_field(name="🔭 Kp-Index", value=f"`{kp}`", inline=True)
                    embed.add_field(name="📍 Sichtbarkeit", value="Deutschland möglich ab Kp 5", inline=True)
                    await channel.send(embed=embed)
                    self.notified = True
        else:
            self.notified = False

    @check_aurora_loop.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(AuroraCog(bot))
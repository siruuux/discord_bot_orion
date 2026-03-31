import discord
from discord.ext import commands, tasks
import requests
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ISS_CHANNEL_ID

# CHANNEL_ID = 1487016411246362664 

TARGET_LAT = 51.7397
TARGET_LON = 8.7236
RADIUS = 2.0  # Grad-Toleranz für "über dem Ziel"

GERMANY_LAT = (46.95, 55.16)
GERMANY_LON = (5.74, 15.04)


""" def get_iss_position():
    response = requests.get("http://api.open-notify.org/iss-now.json", timeout=10)
    data = response.json()
    pos = data["iss_position"]
    return float(pos["latitude"]), float(pos["longitude"]) """

def get_iss_data():
    response = requests.get("https://api.wheretheiss.at/v1/satellites/25544", timeout=10)
    data = response.json()
    return {
        "lat": data["latitude"],
        "lon": data["longitude"],
        "altitude": data["altitude"],
        "velocity": data["velocity"],
        "visibility": data["visibility"]
    }

def get_astronauts():
    response = requests.get("http://api.open-notify.org/astros.json", timeout=10)
    data = response.json()
    # Nur ISS-Crew
    crew = [p["name"] for p in data["people"] if p["craft"] == "ISS"]
    return crew

def iss_over_germany(lat, lon):
    return (GERMANY_LAT[0] < lat < GERMANY_LAT[1]) and (GERMANY_LON[0] < lon < GERMANY_LON[1])


def iss_near_target(lat, lon):
    # Float-Vergleich mit Toleranz statt exakter Gleichheit
    return (abs(lat - TARGET_LAT) < RADIUS) and (abs(lon - TARGET_LON) < RADIUS)

def format_visibility(visibility):
    return "☀️ Tageslicht" if visibility == "daylight" else "🌑 Erdschatten"

def build_iss_embed(data, title, color):
    """ Die Discord Info"""
    embed = discord.Embed(title=title, color=color)
    embed.add_field(name="📍 Position", value=f"`{data['lat']:.4f}°N, {data['lon']:.4f}°E`", inline=False)
    embed.add_field(name="🔭 Höhe", value=f"`{data['altitude']:.1f} km`", inline=True)
    embed.add_field(name="💨 Geschwindigkeit", value=f"`{data['velocity']:.0f} km/h`", inline=True)
    embed.add_field(name="🌍 Status", value=format_visibility(data['visibility']), inline=True)
    return embed


class ISSCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.notified = False  # Verhindert Spam wenn ISS dauerhaft überm Ziel ist
        self.check_iss_loop.start()

    def cog_unload(self):
        self.check_iss_loop.cancel()

    @commands.command(name='iss')
    async def iss_command(self, ctx):
        await ctx.message.delete()
        """Zeigt ob die ISS gerade über Deutschland ist."""
        try:
            data = get_iss_data()
            crew = get_astronauts()
        except Exception as e:
            await ctx.send(f"Fehler: {e}")
            return
        embed = build_iss_embed(data, "🛸 ISS Live Position", color=0x3498db)

        #Deutschland Check
        if iss_over_germany(data["lat"], data["lon"]):
            embed.add_field(name="🇩🇪 Deutschland", value="✅ Gerade über Deutschland!")
        else:
            embed.add_field(name="🇩🇪 Deutschland", value="❌ Gerade nicht über Deutschland!")

        embed.add_field(name="🧑‍🚀 Crew", value="\n".join(f"• {name}" for name in crew), inline=False)
            
        
        channel = self.bot.get_channel(ISS_CHANNEL_ID)
        if not channel:
            await ctx.send("Channel nicht gefunden.")
            return
        await channel.send(embed=embed)

    @tasks.loop(seconds=60)
    async def check_iss_loop(self):
        try:
            data = get_iss_data()
            crew = get_astronauts()
        except Exception:
            return  # API-Fehler still ignorieren im Background-Task

        if iss_near_target(data["lat"], data["lon"]):
            if not self.notified:  # Nur einmal benachrichtigen pro Überflug
                channel = self.bot.get_channel(ISS_CHANNEL_ID)
                if channel:
                    embed = build_iss_embed(data, "🛰️ Die ISS ist gerade über dir sichtbar!", color=0x9b59b6)
                    embed.add_field(name="🧑‍🚀 Crew", value="\n".join(f"• {name}" for name in crew), inline=False)
                    await channel.send(embed=embed)
                    self.notified = True
        else:
            self.notified = False  # Reset wenn ISS wieder weg ist

    @check_iss_loop.before_loop
    async def before_check(self):
        await self.bot.wait_until_ready()  # Warten bis Bot eingeloggt ist


async def setup(bot):
    await bot.add_cog(ISSCog(bot))
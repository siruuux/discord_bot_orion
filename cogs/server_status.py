import discord
from discord.ext import commands, tasks
import psutil
import datetime
from config import SERVER_STATUS_ID

MESSAGE_ID = None  # wird nach erstem Post gesetzt

def get_uptime():
    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.datetime.now() - boot_time
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h {minutes}m {seconds}s"

def build_status_embed():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    embed = discord.Embed(
        title="🖥️ VPS Server Status",
        color=0x3498db,
        timestamp=datetime.datetime.utcnow()
    )
    embed.add_field(name="💻 CPU", value=f"`{cpu}%`", inline=True)
    embed.add_field(name="🧠 RAM", value=f"`{ram.used / 1024**3:.1f} GB / {ram.total / 1024**3:.1f} GB ({ram.percent}%)`", inline=True)
    embed.add_field(name="💾 Disk", value=f"`{disk.used / 1024**3:.1f} GB / {disk.total / 1024**3:.1f} GB ({disk.percent}%)`", inline=True)
    embed.add_field(name="⏱️ Uptime", value=f"`{get_uptime()}`", inline=True)
    embed.set_footer(text="Zuletzt aktualisiert")
    return embed

class ServerStatus(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.message_id = None
        self.status_loop.start()

    def cog_unload(self):
        self.status_loop.cancel()

    @tasks.loop(seconds=30)
    async def status_loop(self):
        channel = self.bot.get_channel(SERVER_STATUS_ID)
        if not channel:
            return

        embed = build_status_embed()

        if self.message_id:
            try:
                msg = await channel.fetch_message(self.message_id)
                await msg.edit(embed=embed)
            except discord.NotFound:
                msg = await channel.send(embed=embed)
                self.message_id = msg.id
        else:
            msg = await channel.send(embed=embed)
            self.message_id = msg.id

    @status_loop.before_loop
    async def before_loop(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(ServerStatus(bot))
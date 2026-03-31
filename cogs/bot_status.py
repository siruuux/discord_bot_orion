# cogs/bot_status.py

import discord
from discord.ext import commands, tasks
import datetime
from config import BOT_STATUS_ID

class BotStatus(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.message_id = None
        self.start_time = datetime.datetime.utcnow()
        self.status_loop.start()

    def cog_unload(self):
        self.status_loop.cancel()

    def get_uptime(self):
        uptime = datetime.datetime.utcnow() - self.start_time
        hours, remainder = divmod(int(uptime.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours}h {minutes}m {seconds}s"

    def build_embed(self):
        cogs = list(self.bot.cogs.keys())

        embed = discord.Embed(
            title="🤖 Orion Bot Status",
            color=0x3498db,
            timestamp=datetime.datetime.utcnow()
        )
        embed.add_field(name="⏱️ Uptime", value=f"`{self.get_uptime()}`", inline=True)
        embed.add_field(name="🧩 Aktive Cogs", value=f"`{len(cogs)}`", inline=True)
        embed.add_field(
            name="📋 Cog Liste",
            value="\n".join(f"• `{cog}`" for cog in cogs) or "Keine",
            inline=False
        )
        embed.set_footer(text="Zuletzt aktualisiert")
        return embed

    @tasks.loop(seconds=30)
    async def status_loop(self):
        channel = self.bot.get_channel(BOT_STATUS_ID)
        if not channel:
            return

        embed = self.build_embed()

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
    await bot.add_cog(BotStatus(bot))
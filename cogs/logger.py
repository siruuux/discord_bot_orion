import discord
from discord.ext import commands, tasks
import asyncio
import datetime
from config import LOG_CHANNEL_ID

berlin = datetime.timezone(datetime.timedelta(hours=2)) # UTC+2 für Mitteleuropäische Sommerzeit

class Logging(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.log_channel_id = LOG_CHANNEL_ID
        self.voice_tracker = {}
        # Counter für die Tageszusammenfassung
        self.count_messages_deleted = 0
        self.count_messages_edited = 0
        self.count_voice_joins = 0
        self.count_voice_leaves = 0
        self.daily_summary_task.start()

    def cog_unload(self):
        self.daily_summary_task.cancel()

    async def send_log(self, embed, summary=False):
        channel = self.bot.get_channel(self.log_channel_id)
        if channel:
            await channel.send(embed=embed)  
        else:
            print(f"Fehler: Kanal nicht gefunden.")

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.author.bot:
            return
        if message.content.startswith("!"):
            return
        self.count_messages_deleted += 1
        embed = discord.Embed(
            title="🚮 Nachricht gelöscht",
            description=f"Gesendet von {message.author.mention} in {message.channel.mention}",
            color=discord.Color.red(),
            timestamp=message.created_at
        )
        embed.add_field(name="Inhalt:", value=message.content or "Kein Textinhalt", inline=False)
        embed.set_footer(text=f"User ID: {message.author.id}")
        await self.send_log(embed)

    @commands.Cog.listener()
    async def on_message_edited(self, before, after):
        if before.author.bot or before.content == after.content:
            return
        self.count_messages_edited += 1
        embed = discord.Embed(
            title="🖋️ Nachricht bearbeitet",
            description=f"Bearbeitet von {before.author.mention} in {before.channel.mention}",
            color=discord.Color.blue(),
            url=after.jump_url
        )
        embed.add_field(name="Vorher:", value=before.content, inline=False)
        embed.add_field(name="Nachher:", value=after.content, inline=False)
        await self.send_log(embed)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if before.channel is None and after.channel is not None:
            self.count_voice_joins += 1
            self.voice_tracker[member.id] = {
                "channel": after.channel.name,
                "joined": datetime.datetime.utcnow()
            }

        elif before.channel is not None and after.channel is None:
            self.count_voice_leaves += 1
            if member.id in self.voice_tracker:
                data = self.voice_tracker.pop(member.id)
                joined = data["joined"]
                left = datetime.datetime.utcnow()
                duration = left - joined
                minutes, seconds = divmod(int(duration.total_seconds()), 60)
                hours, minutes = divmod(minutes, 60)
                embed = discord.Embed(
                    title="🔊 Voice Session beendet",
                    color=discord.Color.orange()
                )
                embed.add_field(name="👤 User", value=member.mention, inline=True)
                embed.add_field(name="📢 Channel", value=data["channel"], inline=True)
                embed.add_field(name="⏱️ Dauer", value=f"{hours}h {minutes}m {seconds}s", inline=True)
                embed.add_field(name="🕐 Von", value=joined.strftime("%H:%M:%S"), inline=True)
                embed.add_field(name="🕐 Bis", value=left.strftime("%H:%M:%S"), inline=True)
                await self.send_log(embed)

        elif before.channel is not None and after.channel is not None and before.channel != after.channel:
            if member.id in self.voice_tracker:
                data = self.voice_tracker[member.id]
                joined = data["joined"]
                left = datetime.datetime.utcnow()
                duration = left - joined
                minutes, seconds = divmod(int(duration.total_seconds()), 60)
                hours, minutes = divmod(minutes, 60)
                embed = discord.Embed(
                    title="🔊 Channel gewechselt",
                    color=discord.Color.blue()
                )
                embed.add_field(name="👤 User", value=member.mention, inline=True)
                embed.add_field(name="📢 Von", value=before.channel.name, inline=True)
                embed.add_field(name="📢 Nach", value=after.channel.name, inline=True)
                embed.add_field(name="⏱️ Dauer", value=f"{hours}h {minutes}m {seconds}s", inline=True)
                embed.add_field(name="🕐 Von", value=joined.strftime("%H:%M:%S"), inline=True)
                embed.add_field(name="🕐 Bis", value=left.strftime("%H:%M:%S"), inline=True)
                await self.send_log(embed)
                self.voice_tracker[member.id] = {
                    "channel": after.channel.name,
                    "joined": datetime.datetime.utcnow()
                }

    @tasks.loop(time=datetime.time(hour=23, minute=59, tzinfo=berlin))
    async def daily_summary_task(self):
        print("daily summary task läuft")
        today = datetime.datetime.utcnow().strftime("%d.%m.%Y")
        embed = discord.Embed(
            title=f"📊 Tageszusammenfassung — {today}",
            color=discord.Color.gold()
        )
        embed.add_field(name="🚮 Nachrichten gelöscht", value=f"`{self.count_messages_deleted}`", inline=True)
        embed.add_field(name="🖋️ Nachrichten bearbeitet", value=f"`{self.count_messages_edited}`", inline=True)
        embed.add_field(name="🔊 Voice Joins", value=f"`{self.count_voice_joins}`", inline=True)
        embed.add_field(name="🔇 Voice Leaves", value=f"`{self.count_voice_leaves}`", inline=True)
        await self.send_log(embed)

        # Counter zurücksetzen
        self.count_messages_deleted = 0
        self.count_messages_edited = 0
        self.count_voice_joins = 0
        self.count_voice_leaves = 0

    @daily_summary_task.before_loop
    async def before_summary(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(Logging(bot))
import discord
from discord.ext import commands, tasks
import random

class StatusCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.status_list = [
            "moderating the server! 🛡️",
            "listening to music! 🎧",
            "break...",
            "coding a new project 💻",
            "taking a nap... 😴",
            "smoking... 🚬",
        ]
        self.change_status.start()
    
    def cog_unload(self):
        self.change_status.cancel()

    @tasks.loop(seconds=10)
    async def change_status(self):
        if not self.bot.is_ready():
            return
        
        new_status = random.choice(self.status_list)
        await self.bot.change_presence(activity=discord.Game(name=new_status))
        print(f"Status changed to: {new_status}")

    @change_status.before_loop
    async def before_change_status(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(StatusCog(bot))
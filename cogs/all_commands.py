import discord
from discord.ext import commands

AVAILABLE_COMMANDS = {
    "!help": "Zeigt alle verfügbaren Commands.",
    "!iss": "Zeigt die aktuelle Position von der ISS und ob über Deutschland (außerdem postet er autom. falls sie Deutschland crossed.)",
    "!aurora": "Zeigt ob in DE gerade Polarlichter zu sehen sind (benachrichtigt genauso Automatisch, wenn KP Index >= 5)",
    "!roles": "Zeigt dir alle verfügbaren Rollen an.",
    "!role": "!role x - Fügt dir die ausgewählte Rolle hinzu"
}

class helpCommand(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help(self, ctx):
        await ctx.message.delete()
        lines =["=== Alle Verfügbaren Commands ===\n"]
        for command, descripton in AVAILABLE_COMMANDS.items():
            lines.append(f"• `{command}` - `{descripton}`")
        await ctx.send("\n".join(lines), delete_after=30)

async def setup(bot):
    await bot.add_cog(helpCommand(bot))
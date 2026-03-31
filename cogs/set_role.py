import discord
from discord.ext import commands

AVAILABLE_ROLES = ["cs", "f1", "minecraft", "ets2"]

class ReactionRoles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="roles")
    async def roles(self, ctx):
        await ctx.message.delete()
        """ Zeigt alle Verfügbaren Rollen"""
        lines = ["=== Verfügbare Rollen ===\n"]
        for role in AVAILABLE_ROLES:
            lines.append(f"• `!role {role.lower()}`")
        await ctx.send("\n".join(lines), delete_after=30)

    @commands.command(name="role")
    async def role(self, ctx, *, role_name: str):
        await ctx.message.delete()
        """Rolle togglen. Verwendung: !role cs2"""
        match = next((r for r in AVAILABLE_ROLES if r.lower() == role_name.lower()), None)

        if match not in AVAILABLE_ROLES:
            await ctx.send(f"❌ Unbekannte Rolle. Verfügbar: {', '.join(AVAILABLE_ROLES)}", delete_after=5)
            return

        role = next((r for r in ctx.guild.roles if r.name.lower() == match.lower()), None)
        if not role:
            await ctx.send(f"❌ Rolle `{match}` existiert nicht auf dem Server.", delete_after=5)
            return

        if role in ctx.author.roles:
            await ctx.author.remove_roles(role)
            await ctx.send(f"✅ **{match}** entfernt.", delete_after=5)
        else:
            await ctx.author.add_roles(role)
            await ctx.send(f"✅ **{match}** hinzugefügt.", delete_after=5)

async def setup(bot):
    await bot.add_cog(ReactionRoles(bot))
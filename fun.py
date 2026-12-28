
    @commands.command()
    async def reverse(self, ctx, *, text: str):
        await ctx.send(
            f"🔄 {text[::-1]}",
            delete_after=15
        )

    @commands.command()
    async def mock(self, ctx, *, text: str):
        result = "".join(
            char.upper() if i % 2 == 0 else char.lower()
            for i, char in enumerate(text)
        )
        await ctx.send(
            f"🤡 {result}",
            delete_after=15
        )

    @commands.command()
    async def hug(self, ctx, member: discord.Member):
        await ctx.send(
            f"🫂 {ctx.author.mention} sends a friendly hug to {member.mention}!",
            delete_after=15
        )

    @commands.command()
    async def highfive(self, ctx, member: discord.Member):
        await ctx.send(
            f"🖐️ {ctx.author.mention} gives {member.mention} a high-five!",
            delete_after=15
        )

    @commands.command()
    async def hack(self, ctx, member: discord.Member):
        await ctx.send(
            f"💻 Hacking {member.display_name}...\n"
            "Scanning... 25%\n"
            "Finding memes... 75%\n"
            "😂 Result: 100% certified legend!",
            delete_after=15
        )

    @commands.command()
    async def compliment(self, ctx, member: discord.Member):
        compliments = [
            "You're awesome! ⭐",
            "You make this server better! 🥀",
            "Your energy is amazing! ⚡",
            "Keep being brilliant! 💎"
        ]
        await ctx.send(
            f"💖 {member.mention}, {random.choice(compliments)}",
            delete_after=15
        )

    @commands.command()
    async def fortune(self, ctx):
        fortunes = [
            "Something exciting is coming! ✨",
            "Today is a good day to learn something new! 📚",
            "Your next idea might be your best! 💡",
            "Good things take time! 🥀"
        ]
        await ctx.send(
            f"🔮 {random.choice(fortunes)}",
            delete_after=15
        )

    @commands.command()
    async def meme(self, ctx):
        memes = [
            "Me: I'll sleep early. Also me at 3 AM: 👁️👄👁️",
            "99% loading... Error: Motivation not found.",
            "My WiFi has more mood swings than me. 📶",
            "Developer life: Fix one bug, create three more. 💀"
        ]
        await ctx.send(
            f"😂 {random.choice(memes)}",
            delete_after=15
        )


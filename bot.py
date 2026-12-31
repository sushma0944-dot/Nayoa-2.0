"""Discord server bot. Prefixes: $ and !. Needs discord.py 2.5+, Pillow 10.1+."""
import asyncio, collections, datetime as dt, hashlib, io, json, os, sqlite3, time, uuid
import aiohttp, discord
from aiohttp import web
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont

intents = discord.Intents.default()
intents.message_content = intents.members = True
bot = commands.Bot(command_prefix=["$", "!"], intents=intents, help_command=None,
                   case_insensitive=True, allowed_mentions=discord.AllowedMentions.none())
db = sqlite3.connect("bot.db")
db.execute("CREATE TABLE IF NOT EXISTS kv(g INTEGER, k TEXT, v TEXT, PRIMARY KEY(g,k))")
CATS, EMOJIS = {}, {}
admin = commands.has_permissions(administrator=True)
manage = commands.has_permissions(manage_guild=True)

def get(g, k, default):
    row = db.execute("SELECT v FROM kv WHERE g=? AND k=?", (g, k)).fetchone()
    return json.loads(row[0]) if row else default

def put(g, k, v):
    db.execute("REPLACE INTO kv VALUES(?,?,?)", (g, k, json.dumps(v)))
    db.commit()

def cmd(cat, *checks):
    def wrap(f):
        for c in checks:
            f = c(f)
        command = bot.command(name=f.__name__.rstrip("_"))(f)
        CATS.setdefault(cat, []).append(command.name)
        return command
    return wrap

async def say(ctx, text):
    await ctx.send(f"{EMOJIS.get(ctx.command.name, '✨')} {text}"[:2000])

def listing(d):
    return "\n".join(f"**{k}**: {v}" for k, v in d.items()) or "Nothing yet."

def change(ctx, key, name, value=None):
    d = get(ctx.guild.id, key, {})
    if value is None:
        d.pop(name, None)
    else:
        d[name] = value
    put(ctx.guild.id, key, d)

RISKY = ("administrator", "manage_guild", "manage_roles", "manage_channels", "manage_messages",
         "kick_members", "ban_members", "moderate_members", "manage_webhooks", "mention_everyone")

def safe(role):
    return (not role.is_default() and not role.managed and role < role.guild.me.top_role
            and not any(getattr(role.permissions, p) for p in RISKY))

async def log(guild, text):
    channel = guild.get_channel(get(guild.id, "config", {}).get("log", 0))
    if channel:
        await channel.send(text[:2000])

# ---- Events ----
@cmd("events", manage)
async def eventadd(ctx, name: str, *, when: str):
    dt.datetime.strptime(when, "%Y-%m-%d %H:%M")
    change(ctx, "events", name, {"when": when + " UTC", "going": []})
    await say(ctx, f"Event {name} created.")

@cmd("events")
async def events(ctx):
    d = get(ctx.guild.id, "events", {})
    await say(ctx, listing({k: f"{v['when']} ({len(v['going'])} going)" for k, v in d.items()}))

@cmd("events")
async def eventjoin(ctx, name: str):
    e = get(ctx.guild.id, "events", {})[name]
    e["going"] = sorted(set(e["going"]) | {ctx.author.id})
    change(ctx, "events", name, e)
    await say(ctx, "You're in!")

@cmd("events")
async def eventleave(ctx, name: str):
    e = get(ctx.guild.id, "events", {})[name]
    e["going"] = [i for i in e["going"] if i != ctx.author.id]
    change(ctx, "events", name, e)
    await say(ctx, "You left the event.")

@cmd("events", manage)
async def eventdel(ctx, name: str):
    change(ctx, "events", name)
    await say(ctx, "Deleted.")

# ---- Reaction roles ----
@cmd("roles", admin)
async def rolepanel(ctx, emoji: str, *, role: discord.Role):
    if not safe(role):
        return await say(ctx, "That role is too powerful or above mine.")
    msg = await ctx.send(f"React {emoji} to get **{role.name}**")
    await msg.add_reaction(emoji)
    change(ctx, "panels", str(msg.id), [emoji, role.id])

async def react(p, add):
    panel = get(p.guild_id, "panels", {}).get(str(p.message_id))
    if not panel or str(p.emoji) != panel[0]:
        return
    guild = bot.get_guild(p.guild_id)
    member, role = guild.get_member(p.user_id), guild.get_role(panel[1])
    if member and not member.bot and role and safe(role):
        await (member.add_roles if add else member.remove_roles)(role)

@bot.event
async def on_raw_reaction_add(p):
    await react(p, True)

@bot.event
async def on_raw_reaction_remove(p):
    await react(p, False)

# ---- Integrations ----
async def fetch(url, **params):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
        async with s.get(url, params=params) as r:
            r.raise_for_status()
            return await r.json()

@cmd("integrations")
async def github(ctx, owner: str, repo: str):
    d = await fetch(f"https://api.github.com/repos/{owner}/{repo}")
    await say(ctx, f"{d['full_name']}: ⭐ {d['stargazers_count']} {d['html_url']}")

@cmd("integrations")
async def weather(ctx, *, city: str):
    g = (await fetch("https://geocoding-api.open-meteo.com/v1/search", name=city, count=1))["results"][0]
    w = await fetch("https://api.open-meteo.com/v1/forecast", latitude=g["latitude"],
                    longitude=g["longitude"], current="temperature_2m")
    await say(ctx, f"{g['name']}: {w['current']['temperature_2m']}°C")

# ---- Developer ----
@cmd("developer")
async def ping(ctx):
    await say(ctx, f"{bot.latency * 1000:.0f} ms")

@cmd("developer")
async def snowflake(ctx, id: int):
    await say(ctx, f"Created <t:{int(discord.utils.snowflake_time(id).timestamp())}:F>")

@cmd("developer")
async def jsonformat(ctx, *, text: str):
    await say(ctx, f"```json\n{json.dumps(json.loads(text), indent=2)[:1900]}\n```")

@cmd("developer")
async def uuidgen(ctx):
    await say(ctx, str(uuid.uuid4()))

# ---- Configuration ----
@cmd("config", admin)
async def setlog(ctx, channel: discord.TextChannel):
    change(ctx, "config", "log", channel.id)
    await say(ctx, f"Logging to {channel.mention}")

@cmd("config", admin)
async def antispam(ctx, on: bool):
    change(ctx, "config", "antispam", on)
    await say(ctx, f"Anti-spam: {on}")

@cmd("config", admin)
async def antiraid(ctx, on: bool):
    change(ctx, "config", "antiraid", on)
    await say(ctx, f"Anti-raid: {on}")

@cmd("config", manage)
async def settings(ctx):
    await say(ctx, listing(get(ctx.guild.id, "config", {})))

# ---- Applications ----
@cmd("applications")
async def apply(ctx, *, answer: str):
    change(ctx, "apps", str(ctx.author.id), {"status": "pending", "text": answer[:500]})
    await say(ctx, "Application sent.")

@cmd("applications", admin)
async def applications(ctx):
    d = get(ctx.guild.id, "apps", {})
    await say(ctx, listing({f"<@{k}>": f"{v['status']}: {v['text'][:100]}" for k, v in d.items()}))

async def review(ctx, member, status):
    a = get(ctx.guild.id, "apps", {})[str(member.id)]
    change(ctx, "apps", str(member.id), {**a, "status": status})
    await say(ctx, f"{member.display_name}: {status}")

@cmd("applications", admin)
async def accept(ctx, member: discord.Member):
    await review(ctx, member, "accepted")

@cmd("applications", admin)
async def deny(ctx, member: discord.Member):
    await review(ctx, member, "denied")

# ---- Staff ----
@cmd("staff", commands.has_permissions(moderate_members=True))
async def duty(ctx, on: bool):
    change(ctx, "duty", str(ctx.author.id), True if on else None)
    await say(ctx, f"On duty: {on}")

@cmd("staff")
async def onduty(ctx):
    await say(ctx, " ".join(f"<@{i}>" for i in get(ctx.guild.id, "duty", {})) or "Nobody.")

@cmd("staff", admin)
async def strike(ctx, member: discord.Member, *, reason: str):
    s = get(ctx.guild.id, "strikes", {}).get(str(member.id), [])
    change(ctx, "strikes", str(member.id), s + [reason[:200]])
    await say(ctx, f"Strike {len(s) + 1} recorded.")

@cmd("staff", admin)
async def strikes(ctx, member: discord.Member):
    await say(ctx, "\n".join(get(ctx.guild.id, "strikes", {}).get(str(member.id), [])) or "None.")

@cmd("staff", admin)
async def clearstrikes(ctx, member: discord.Member):
    change(ctx, "strikes", str(member.id))
    await say(ctx, "Cleared.")

# ---- Rewards and marketplace ----
def points(ctx, member, amount=0):
    d = get(ctx.guild.id, "points", {})
    d[str(member.id)] = d.get(str(member.id), 0) + amount
    put(ctx.guild.id, "points", d)
    return d[str(member.id)]

@cmd("rewards")
async def daily(ctx):
    last = get(ctx.guild.id, "daily", {}).get(str(ctx.author.id), 0)
    if time.time() - last < 86400:
        return await say(ctx, f"Come back <t:{int(last + 86400)}:R>")
    change(ctx, "daily", str(ctx.author.id), time.time())
    await say(ctx, f"+100. Balance: {points(ctx, ctx.author, 100)}")

@cmd("rewards")
async def balance(ctx, member: discord.Member = None):
    await say(ctx, f"{points(ctx, member or ctx.author)} points")

@cmd("rewards")
async def leaderboard(ctx):
    top = sorted(get(ctx.guild.id, "points", {}).items(), key=lambda x: -x[1])[:10]
    await say(ctx, "\n".join(f"<@{k}>: {v}" for k, v in top) or "Empty.")

@cmd("rewards", admin)
async def reward(ctx, member: discord.Member, amount: commands.Range[int, 1, 1000000]):
    await say(ctx, f"Balance: {points(ctx, member, amount)}")

@cmd("market", manage)
async def additem(ctx, name: str, price: commands.Range[int, 1, 1000000]):
    change(ctx, "shop", name, price)
    await say(ctx, "Item added.")

@cmd("market", manage)
async def removeitem(ctx, name: str):
    change(ctx, "shop", name)
    await say(ctx, "Item removed.")

@cmd("market")
async def shop(ctx):
    await say(ctx, listing(get(ctx.guild.id, "shop", {})))

@cmd("market")
async def buy(ctx, name: str):
    price = get(ctx.guild.id, "shop", {})[name]
    if points(ctx, ctx.author) < price:
        return await say(ctx, "Not enough points.")
    points(ctx, ctx.author, -price)
    inv = get(ctx.guild.id, "inv", {}).get(str(ctx.author.id), [])
    change(ctx, "inv", str(ctx.author.id), inv + [name])
    await say(ctx, f"Bought {name}.")

@cmd("market")
async def inventory(ctx):
    await say(ctx, ", ".join(get(ctx.guild.id, "inv", {}).get(str(ctx.author.id), [])) or "Empty.")

# ---- Custom commands ----
@cmd("custom", manage)
async def addcmd(ctx, name: str, *, response: str):
    if bot.get_command(name):
        return await say(ctx, "That name is taken.")
    change(ctx, "custom", name.lower(), response[:1500])
    await say(ctx, "Saved.")

@cmd("custom", manage)
async def delcmd(ctx, name: str):
    change(ctx, "custom", name.lower())
    await say(ctx, "Removed.")

@cmd("custom")
async def customs(ctx):
    await say(ctx, ", ".join(get(ctx.guild.id, "custom", {})) or "None.")

# ---- Anti-raid and anti-spam ----
joins, recent = collections.defaultdict(collections.deque), collections.defaultdict(collections.deque)

def burst(queue, seconds, limit):
    now = time.monotonic()
    queue.append(now)
    while now - queue[0] > seconds:
        queue.popleft()
    return len(queue) > limit

@bot.event
async def on_member_join(m):
    if get(m.guild.id, "config", {}).get("antiraid") and burst(joins[m.guild.id], 30, 8):
        await m.timeout(dt.timedelta(minutes=10), reason="Possible raid")
        await log(m.guild, f"🛡️ Raid protection timed out {m}")

@cmd("antiraid", admin)
async def lockdown(ctx, on: bool):
    over = ctx.channel.overwrites_for(ctx.guild.default_role)
    over.send_messages = False if on else None
    await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=over)
    await say(ctx, f"Lockdown: {on}")

@cmd("antispam", manage)
async def blockword(ctx, word: str):
    change(ctx, "blocked", word.lower(), True)
    await say(ctx, "Blocked.")

@cmd("antispam", manage)
async def unblockword(ctx, word: str):
    change(ctx, "blocked", word.lower())
    await say(ctx, "Unblocked.")

@bot.event
async def on_message(m):
    if m.author.bot or not m.guild:
        return
    if get(m.guild.id, "config", {}).get("antispam") and not m.author.guild_permissions.manage_messages:
        if any(w in m.content.lower() for w in get(m.guild.id, "blocked", {})):
            return await m.delete()
        if burst(recent[m.guild.id, m.author.id], 5, 5):
            return await m.author.timeout(dt.timedelta(minutes=1), reason="Spam")
    await bot.process_commands(m)

# ---- Audit ----
@bot.event
async def on_message_delete(m):
    if m.guild and not m.author.bot:
        await log(m.guild, f"🗑️ {m.author} in {m.channel.mention}: {m.content}")

@bot.event
async def on_message_edit(a, b):
    if a.guild and not a.author.bot and a.content != b.content:
        await log(a.guild, f"✏️ {a.author}: {a.content} → {b.content}")

@cmd("audit", commands.has_permissions(view_audit_log=True))
async def auditlog(ctx):
    rows = [f"{e.user}: {e.action.name} → {e.target}" async for e in ctx.guild.audit_logs(limit=10)]
    await say(ctx, "\n".join(rows))

@cmd("audit")
async def userinfo(ctx, member: discord.Member = None):
    m = member or ctx.author
    await say(ctx, f"{m} joined {discord.utils.format_dt(m.joined_at)}, created {discord.utils.format_dt(m.created_at)}")

# ---- Database ----
@cmd("database", admin)
async def dbstats(ctx):
    n = db.execute("SELECT COUNT(*) FROM kv WHERE g=?", (ctx.guild.id,)).fetchone()[0]
    await say(ctx, f"{n} records for this server")

@cmd("database", admin)
async def export(ctx):
    rows = db.execute("SELECT k,v FROM kv WHERE g=?", (ctx.guild.id,)).fetchall()
    data = json.dumps({k: json.loads(v) for k, v in rows}, indent=2).encode()
    await ctx.author.send(file=discord.File(io.BytesIO(data), "server-data.json"))
    await say(ctx, "Sent to your DMs.")

@cmd("database", commands.is_owner())
async def backup(ctx):
    await ctx.author.send(file=discord.File("bot.db"))
    await say(ctx, "Backup sent.")

# ---- Help, dashboard, emoji, errors ----
@cmd("general")
async def help_(ctx, category: str = None):
    if category in CATS:
        return await say(ctx, ", ".join(f"`{n}`" for n in CATS[category]))
    await say(ctx, "`!help <category>`: " + ", ".join(CATS))

async def home(request):
    return web.Response(text=f"Online. Servers: {len(bot.guilds)}. Commands: {len(bot.commands)}.")

def draw(name):
    img = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 127, 127), 28, fill=tuple(b // 2 + 60 for b in hashlib.sha256(name.encode()).digest()[:3]))
    d.text((64, 64), name[:3], font=ImageFont.load_default(56), fill="white", anchor="mm")
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()

async def load_emojis():
    EMOJIS.update({e.name: str(e) for e in await bot.fetch_application_emojis()})
    for c in list(bot.commands):
        if c.name not in EMOJIS:
            try:
                EMOJIS[c.name] = str(await bot.create_application_emoji(name=c.name, image=draw(c.name)))
            except discord.HTTPException as err:
                print(c.name, err)

@bot.event
async def setup_hook():
    bot.emoji_task = asyncio.create_task(load_emojis())
    if os.getenv("PORT"):  # web dashboard (status page)
        app = web.Application()
        app.router.add_get("/", home)
        runner = web.AppRunner(app)
        await runner.setup()
        await web.TCPSite(runner, "0.0.0.0", int(os.environ["PORT"])).start()

@bot.check
def server_only(ctx):
    return ctx.guild is not None

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        reply = ctx.guild and get(ctx.guild.id, "custom", {}).get(ctx.invoked_with.lower())
        if reply:
            await ctx.send(reply)
        return
    print(repr(error))
    await ctx.send("⚠️ Check your input and permissions.")

import random, re
from pathlib import Path

def above(ctx, m):
    me, a = ctx.guild.me, ctx.author
    if m == a or m.top_role >= me.top_role or (a != ctx.guild.owner and m.top_role >= a.top_role):
        raise commands.CheckFailure("role hierarchy")

def perm(**p):
    return commands.has_permissions(**p)

def toggle(name, key):
    async def f(ctx, on: bool):
        change(ctx, "config", key, on)
        await say(ctx, f"{name}: {on}")
    f.__name__ = key
    cmd("automod", manage)(f)

# Moderation
@cmd("moderation", perm(ban_members=True))
async def ban(ctx, m: discord.Member, *, reason: str = None):
    above(ctx, m); await m.ban(reason=reason); await say(ctx, f"Banned {m}")
@cmd("moderation", perm(ban_members=True))
async def unban(ctx, user: discord.User):
    await ctx.guild.unban(user); await say(ctx, f"Unbanned {user}")
@cmd("moderation", perm(kick_members=True))
async def kick(ctx, m: discord.Member, *, reason: str = None):
    above(ctx, m); await m.kick(reason=reason); await say(ctx, f"Kicked {m}")
@cmd("moderation", perm(moderate_members=True))
async def mute(ctx, m: discord.Member, minutes: commands.Range[int, 1, 40000]):
    above(ctx, m); await m.timeout(dt.timedelta(minutes=minutes)); await say(ctx, f"Muted {m}")
@cmd("moderation", perm(moderate_members=True))
async def unmute(ctx, m: discord.Member):
    above(ctx, m); await m.timeout(None); await say(ctx, f"Unmuted {m}")
@cmd("moderation", perm(moderate_members=True))
async def warn(ctx, m: discord.Member, *, reason: str):
    above(ctx, m)
    w = get(ctx.guild.id, "warns", {}).get(str(m.id), []) + [reason[:200]]
    change(ctx, "warns", str(m.id), w); await say(ctx, f"{m} now has {len(w)} warnings")
@cmd("moderation", perm(moderate_members=True))
async def warnings(ctx, m: discord.Member):
    await say(ctx, "\n".join(get(ctx.guild.id, "warns", {}).get(str(m.id), [])) or "None.")
@cmd("moderation", perm(manage_messages=True))
async def purge(ctx, n: commands.Range[int, 1, 100]):
    await ctx.channel.purge(limit=n + 1)

# Tickets
@cmd("tickets")
async def ticket(ctx):
    name = f"ticket-{ctx.author.id}"
    if discord.utils.get(ctx.guild.text_channels, name=name):
        return await say(ctx, "You already have one.")
    see = discord.PermissionOverwrite(view_channel=True)
    ch = await ctx.guild.create_text_channel(name, overwrites={
        ctx.guild.default_role: discord.PermissionOverwrite(view_channel=False),
        ctx.author: see, ctx.guild.me: see})
    await say(ctx, f"Opened {ch.mention}")
@cmd("tickets")
async def close(ctx):
    n = ctx.channel.name
    if n.startswith("ticket-") and (n.endswith(str(ctx.author.id)) or ctx.author.guild_permissions.manage_channels):
        await ctx.channel.delete()

# Shop (roles bought with points)
@cmd("shop", admin)
async def roleitem(ctx, price: commands.Range[int, 1, 1000000], *, role: discord.Role):
    if not safe(role):
        return await say(ctx, "Unsafe role.")
    change(ctx, "roleshop", str(role.id), price); await say(ctx, "Added.")
@cmd("shop")
async def roleshop(ctx):
    await say(ctx, listing({f"<@&{k}>": v for k, v in get(ctx.guild.id, "roleshop", {}).items()}))
@cmd("shop")
async def buyrole(ctx, *, role: discord.Role):
    price = get(ctx.guild.id, "roleshop", {})[str(role.id)]
    if not safe(role) or role in ctx.author.roles or points(ctx, ctx.author) < price:
        return await say(ctx, "Can't buy that.")
    await ctx.author.add_roles(role); points(ctx, ctx.author, -price); await say(ctx, "Bought.")

# Giveaways
@cmd("giveaways", manage)
async def gstart(ctx, minutes: commands.Range[int, 1, 10080], *, prize: str):
    msg = await ctx.send(f"🎉 **{prize}**: react 🎉 within {minutes} min")
    await msg.add_reaction("🎉")
    await asyncio.sleep(minutes * 60)
    await greroll(ctx, msg.id)
@cmd("giveaways", manage)
async def greroll(ctx, message_id: int):
    msg = await ctx.channel.fetch_message(message_id)
    r = discord.utils.get(msg.reactions, emoji="🎉")
    users = [u async for u in r.users() if not u.bot] if r and msg.author == bot.user else []
    await ctx.send(f"Winner: {random.choice(users).mention}" if users else "No entries.",
                   allowed_mentions=discord.AllowedMentions(users=True))

# Member, stats, utility
@cmd("member")
async def avatar(ctx, m: discord.Member = None):
    await say(ctx, (m or ctx.author).display_avatar.url)
@cmd("member")
async def roles(ctx, m: discord.Member = None):
    await say(ctx, ", ".join(r.name for r in (m or ctx.author).roles[1:]) or "No roles.")
@cmd("stats")
async def serverstats(ctx):
    g = ctx.guild
    await say(ctx, f"{g.member_count} members, {len(g.channels)} channels, {len(g.roles)} roles")
@cmd("stats")
async def botstats(ctx):
    await say(ctx, f"{len(bot.guilds)} servers, {len(bot.commands)} commands")
@cmd("utility")
async def poll(ctx, *, question: str):
    msg = await ctx.send(f"📊 {question}")
    await msg.add_reaction("👍"); await msg.add_reaction("👎")
@cmd("utility")
async def remind(ctx, minutes: commands.Range[int, 1, 10080], *, text: str):
    await say(ctx, "I'll remind you."); await asyncio.sleep(minutes * 60)
    await ctx.author.send(f"⏰ {text}")

# Security
@cmd("security", admin)
async def minage(ctx, days: commands.Range[int, 0, 365]):
    change(ctx, "config", "minage", days); await say(ctx, f"Accounts under {days} days will be kicked.")
@cmd("security", perm(manage_channels=True))
async def slowmode(ctx, seconds: commands.Range[int, 0, 21600]):
    await ctx.channel.edit(slowmode_delay=seconds); await say(ctx, "Set.")

# Fun and games
@cmd("fun")
async def eightball(ctx, *, q: str):
    await say(ctx, random.choice(["Yes", "No", "Maybe", "Ask later", "Definitely"]))
@cmd("fun")
async def joke(ctx):
    await say(ctx, random.choice(["Why did the bot go to therapy? Too many unresolved promises.",
        "I told a UDP joke. Not sure you got it.", "There's no place like 127.0.0.1."]))
@cmd("fun")
async def choose(ctx, *options: str):
    await say(ctx, random.choice(options))
@cmd("games")
async def rps(ctx, pick: str):
    wins = dict(rock="scissors", paper="rock", scissors="paper")
    p, b = pick.lower(), random.choice(list(wins))
    result = "Tie" if p == b else "You win" if wins[p] == b else "I win"
    await say(ctx, f"I chose {b}. {result}!")
@cmd("games")
async def dice(ctx, sides: commands.Range[int, 2, 1000] = 6):
    await say(ctx, f"🎲 {random.randint(1, sides)}")
@cmd("games")
async def guess(ctx, n: commands.Range[int, 1, 10]):
    x = random.randint(1, 10); await say(ctx, "Correct!" if n == x else f"It was {x}.")

# Economy, achievements, social
def cooldown(rate, per):
    return commands.cooldown(rate, per, commands.BucketType.member)
@cmd("economy", cooldown(1, 3600))
async def work(ctx):
    n = random.randint(20, 80); points(ctx, ctx.author, n); await say(ctx, f"Earned {n}.")
@cmd("economy")
async def pay(ctx, m: discord.Member, n: commands.Range[int, 1, 1000000]):
    if m.bot or points(ctx, ctx.author) < n:
        return await say(ctx, "Can't pay that.")
    points(ctx, ctx.author, -n); points(ctx, m, n); await say(ctx, "Paid.")
@cmd("economy", cooldown(1, 10))
async def gamble(ctx, n: commands.Range[int, 1, 1000]):
    if points(ctx, ctx.author) < n:
        return await say(ctx, "Not enough.")
    delta = random.choice([n, -n])
    await say(ctx, f"Balance: {points(ctx, ctx.author, delta)}")
def xp(g, uid):
    return get(g, "xp", {}).get(str(uid), 0)
@cmd("achievements")
async def achievements(ctx):
    x, p = xp(ctx.guild.id, ctx.author.id), points(ctx, ctx.author)
    got = [n for n, ok in [("First words", x > 0), ("Chatterbox", x >= 1000), ("Rich", p >= 1000)] if ok]
    await say(ctx, ", ".join(got) or "None yet.")
@cmd("social")
async def hug(ctx, m: discord.Member):
    await say(ctx, f"{ctx.author.mention} hugs {m.mention}")
@cmd("social", cooldown(1, 86400))
async def rep(ctx, m: discord.Member):
    if m == ctx.author:
        return await say(ctx, "Not yourself.")
    n = get(ctx.guild.id, "rep", {}).get(str(m.id), 0) + 1
    change(ctx, "rep", str(m.id), n); await say(ctx, f"{m.display_name} has {n} rep.")

# Leveling
@cmd("leveling")
async def rank(ctx, m: discord.Member = None):
    x = xp(ctx.guild.id, (m or ctx.author).id); await say(ctx, f"Level {int((x / 100) ** .5)}, {x} XP")
@cmd("leveling")
async def ranks(ctx):
    top = sorted(get(ctx.guild.id, "xp", {}).items(), key=lambda i: -i[1])[:10]
    await say(ctx, "\n".join(f"<@{k}>: {v}" for k, v in top) or "Empty.")

xp_seen = {}
@bot.listen("on_message")
async def extras(m):
    if m.author.bot or not m.guild:
        return
    g, key = m.guild.id, (m.guild.id, m.author.id)
    c = get(g, "config", {})
    if not m.author.guild_permissions.manage_messages:
        caps = len(m.content) > 10 and m.content.isupper()
        invite = re.search(r"discord(\.gg|(app)?\.com/invite)/", m.content, re.I)
        if (c.get("nocaps") and caps) or (c.get("noinvites") and invite):
            return await m.delete()
    if time.time() - xp_seen.get(key, 0) > 60:
        xp_seen[key] = time.time()
        d = get(g, "xp", {})
        d[str(m.author.id)] = d.get(str(m.author.id), 0) + (30 if get(0, "premium", {}).get(str(g)) else 15)
        put(g, "xp", d)

toggle("No invites", "noinvites")
toggle("No caps", "nocaps")

# Welcome, auto roles, logging
@cmd("welcome", manage)
async def setwelcome(ctx, ch: discord.TextChannel, *, text: str):
    change(ctx, "config", "welcome", [ch.id, text]); await say(ctx, "Saved. {user} is replaced.")
@cmd("welcome", manage)
async def setgoodbye(ctx, ch: discord.TextChannel, *, text: str):
    change(ctx, "config", "goodbye", [ch.id, text]); await say(ctx, "Saved.")
@cmd("autoroles", admin)
async def autorole(ctx, *, role: discord.Role = None):
    if role and not safe(role):
        return await say(ctx, "Unsafe role.")
    change(ctx, "config", "autorole", role.id if role else None); await say(ctx, "Saved.")
@cmd("logging", admin)
async def logoff(ctx):
    change(ctx, "config", "log"); await say(ctx, "Logging off.")

async def greet(m, key):
    data = get(m.guild.id, "config", {}).get(key)
    ch = data and m.guild.get_channel(data[0])
    if ch:
        await ch.send(data[1].replace("{user}", m.mention)[:2000],
                      allowed_mentions=discord.AllowedMentions(users=True))

@bot.listen("on_member_join")
async def joined(m):
    c = get(m.guild.id, "config", {})
    if (discord.utils.utcnow() - m.created_at).days < c.get("minage", 0):
        return await m.kick(reason="Account too new")
    role = m.guild.get_role(c.get("autorole", 0))
    if role and safe(role):
        await m.add_roles(role)
    await greet(m, "welcome")
    await log(m.guild, f"📥 {m} joined")

@bot.listen("on_member_remove")
async def left(m):
    await greet(m, "goodbye"); await log(m.guild, f"📤 {m} left")

@bot.listen("on_member_ban")
async def banned(guild, user):
    await log(guild, f"🔨 {user} banned")

# Embeds, notifications, suggestions, reports
@cmd("embeds", perm(manage_messages=True))
async def embed(ctx, *, text: str):
    title, _, body = text.partition("|")
    await ctx.send(embed=discord.Embed(title=title[:256], description=body[:4000]))
@cmd("embeds", perm(manage_messages=True))
async def editembed(ctx, message_id: int, *, text: str):
    title, _, body = text.partition("|")
    msg = await ctx.channel.fetch_message(message_id)
    await msg.edit(embed=discord.Embed(title=title[:256], description=body[:4000]))
@cmd("notifications")
async def subscribe(ctx, on: bool = True):
    change(ctx, "subs", str(ctx.author.id), True if on else None); await say(ctx, f"Subscribed: {on}")
@cmd("notifications", admin)
async def notify(ctx, *, text: str):
    for uid in get(ctx.guild.id, "subs", {}):
        m = ctx.guild.get_member(int(uid))
        if m:
            try:
                await m.send(f"🔔 {ctx.guild.name}: {text[:1800]}")
            except discord.HTTPException:
                pass
            await asyncio.sleep(1)
    await say(ctx, "Sent.")
@cmd("suggestions", cooldown(1, 60))
async def suggest(ctx, *, idea: str):
    msg = await ctx.send(f"🗳️ {ctx.author.display_name}: {idea[:1500]}")
    await msg.add_reaction("👍"); await msg.add_reaction("👎")
    change(ctx, "ideas", str(msg.id), [idea[:200], "open"])
@cmd("suggestions", manage)
async def decide(ctx, message_id: str, status: str):
    idea = get(ctx.guild.id, "ideas", {})[message_id]
    change(ctx, "ideas", message_id, [idea[0], status[:30]]); await say(ctx, f"Marked {status[:30]}")
@cmd("reports", admin)
async def setreports(ctx, ch: discord.TextChannel):
    change(ctx, "config", "reports", ch.id); await say(ctx, "Saved.")
@cmd("reports", cooldown(1, 60))
async def report(ctx, m: discord.Member, *, reason: str):
    ch = ctx.guild.get_channel(get(ctx.guild.id, "config", {}).get("reports", 0))
    if not ch:
        return await say(ctx, "Reports aren't set up.")
    await ch.send(f"📝 {ctx.author} reported {m}: {reason[:1500]}")
    await ctx.message.delete()

# Music: plays files from the music/ folder
def tracks_():
    return {p.stem.lower(): p for p in Path("music").glob("*.mp3")}
@cmd("music")
async def tracks(ctx):
    await say(ctx, ", ".join(tracks_()) or "Add mp3 files to music/")
@cmd("music")
async def play(ctx, *, name: str):
    path, voice = tracks_()[name.lower()], ctx.voice_client
    voice = voice or await ctx.author.voice.channel.connect()
    if voice.channel != ctx.author.voice.channel:
        return await say(ctx, "Join my voice channel.")
    voice.stop(); voice.play(discord.FFmpegPCMAudio(str(path))); await say(ctx, f"Playing {path.stem}")
@cmd("music")
async def stop(ctx):
    if ctx.voice_client and ctx.author.voice and ctx.author.voice.channel == ctx.voice_client.channel:
        await ctx.voice_client.disconnect()

# Owner and premium
@cmd("owner", commands.is_owner())
async def servers(ctx):
    await ctx.author.send("\n".join(f"{g.name} {g.id}" for g in bot.guilds)[:2000])
@cmd("owner", commands.is_owner())
async def leaveserver(ctx, guild_id: int):
    await bot.get_guild(guild_id).leave()
@cmd("owner", commands.is_owner())
async def shutdown(ctx):
    await say(ctx, "Bye."); await bot.close()
@cmd("premium", commands.is_owner())
async def setpremium(ctx, guild_id: int, on: bool):
    d = get(0, "premium", {}); d[str(guild_id)] = on; put(0, "premium", d); await say(ctx, "Saved.")
@cmd("premium")
async def premium(ctx):
    on = get(0, "premium", {}).get(str(ctx.guild.id))
    await say(ctx, "Premium: double XP active." if on else "Not premium.")

if __name__ == "__main__":
    bot.run(os.environ["DISCORD_TOKEN"])

import discord
from discord.ext import commands
from discord import app_commands
import random
import asyncio
import json
import os
from datetime import datetime

# -------------------------
# Configuration / Intents
# -------------------------
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# -------------------------
# Slash command(s) - required for Active Developer badge
# -------------------------
@bot.tree.command(name="ping", description="Check the bot's latency (slash command)")
async def ping_slash(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"Pong! Latency: {latency}ms")

# Optional extra slash commands (small extras)
@bot.tree.command(name="hello", description="Say hello to the bot (slash)")
async def hello_slash(interaction: discord.Interaction):
    await interaction.response.send_message(f"Hello {interaction.user.mention}! 👋")

# -------------------------
# Data store (placeholder)
# -------------------------
user_data = {}  # replace with persistent DB in production

# -------------------------
# Events
# -------------------------
@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guild(s)')
    # Sync slash commands (global). Global can take up to 1 hour to propagate,
    # but will be available faster for many accounts; per-guild sync is faster if needed.
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"Error syncing slash commands: {e}")
    try:
        await bot.change_presence(activity=discord.Game(name="!help or /ping"))
    except Exception as e:
        print(f"Could not set presence: {e}")

@bot.event
async def on_member_join(member):
    try:
        channel = discord.utils.get(member.guild.channels, name='general')
        if channel:
            embed = discord.Embed(
                title="Welcome!",
                description=f"Welcome to the server, {member.mention}!",
                color=0x00ff00
            )
            await channel.send(embed=embed)
    except Exception as e:
        print(f"Error in welcome message: {e}")

# -------------------------
# Prefix commands (all merged)
# -------------------------
@bot.command(name='hello')
async def hello(ctx):
    """Say hello to the bot"""
    await ctx.send(f'Hello {ctx.author.mention}! 👋')

@bot.command(name='ping')
async def ping(ctx):
    """Check bot latency"""
    latency = round(bot.latency * 1000)
    await ctx.send(f'Pong! Latency: {latency}ms')

@bot.command(name='roll')
async def roll_dice(ctx, sides: int = 6):
    """Roll a dice (default 6-sided)"""
    if sides < 2:
        await ctx.send("Dice must have at least 2 sides!")
        return
    result = random.randint(1, sides)
    await ctx.send(f'🎲 You rolled a {result} on a {sides}-sided dice!')

@bot.command(name='coinflip')
async def coinflip(ctx):
    """Flip a coin"""
    result = random.choice(['Heads', 'Tails'])
    emoji = '🪙' if result == 'Heads' else '🥨'
    await ctx.send(f'{emoji} {result}!')

@bot.command(name='8ball')
async def eight_ball(ctx, *, question):
    """Ask the magic 8-ball a question"""
    responses = [
        "It is certain", "Without a doubt", "Yes definitely",
        "You may rely on it", "As I see it, yes", "Most likely",
        "Yes", "Signs point to yes", "Reply hazy, try again",
        "Ask again later", "Better not tell you now",
        "Cannot predict now", "Concentrate and ask again",
        "Don't count on it", "My reply is no", "My sources say no",
        "Outlook not so good", "Very doubtful"
    ]
    embed = discord.Embed(
        title="🎱 Magic 8-Ball",
        description=f"**Question:** {question}\n**Answer:** {random.choice(responses)}",
        color=0x000000
    )
    await ctx.send(embed=embed)

@bot.command(name='userinfo')
async def user_info(ctx, member: discord.Member = None):
    """Get information about a user"""
    if member is None:
        member = ctx.author
    embed = discord.Embed(title=f"User Info: {member.display_name}", color=member.color)
    avatar_url = member.avatar.url if member.avatar else member.default_avatar.url
    embed.set_thumbnail(url=avatar_url)
    embed.add_field(name="Username", value=f"{member.name}#{member.discriminator}", inline=True)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d") if member.joined_at else "Unknown", inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Roles", value=len(member.roles) - 1, inline=True)
    embed.add_field(name="Top Role", value=member.top_role.mention, inline=True)
    await ctx.send(embed=embed)

@bot.command(name='serverinfo')
async def server_info(ctx):
    """Get information about the server"""
    guild = ctx.guild
    embed = discord.Embed(title=f"Server Info: {guild.name}", color=0x0099ff)
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Text Channels", value=len(guild.text_channels), inline=True)
    embed.add_field(name="Voice Channels", value=len(guild.voice_channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    await ctx.send(embed=embed)

@bot.command(name='poll')
async def poll(ctx, *, question):
    """Create a simple yes/no poll"""
    embed = discord.Embed(title="📊 Poll", description=question, color=0xffd700)
    embed.set_footer(text=f"Poll by {ctx.author.display_name}")
    message = await ctx.send(embed=embed)
    await message.add_reaction('✅')  # Yes
    await message.add_reaction('❌')  # No

@bot.command(name='remind')
async def remind_me(ctx, time: int, *, reminder):
    """Set a reminder (time in minutes)"""
    if time > 1440:  # 24 hours
        await ctx.send("Reminder can't be longer than 24 hours!")
        return
    await ctx.send(f"I'll remind you about '{reminder}' in {time} minute(s)!")
    await asyncio.sleep(time * 60)
    embed = discord.Embed(title="⏰ Reminder", description=reminder, color=0xff6b6b)
    await ctx.send(f"{ctx.author.mention}", embed=embed)

@bot.command(name='quote')
async def random_quote(ctx):
    """Get a random inspirational quote"""
    quotes = [
        "The only way to do great work is to love what you do. - Steve Jobs",
        "Innovation distinguishes between a leader and a follower. - Steve Jobs",
        "Life is what happens to you while you're busy making other plans. - John Lennon",
        "The future belongs to those who believe in the beauty of their dreams. - Eleanor Roosevelt",
        "It is during our darkest moments that we must focus to see the light. - Aristotle",
        "Success is not final, failure is not fatal: it is the courage to continue that counts. - Winston Churchill"
    ]
    embed = discord.Embed(title="💭 Random Quote", description=random.choice(quotes), color=0x9932cc)
    await ctx.send(embed=embed)

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    """Clear messages (requires manage_messages permission)"""
    if amount > 100:
        await ctx.send("Can't delete more than 100 messages at once!")
        return
    deleted = await ctx.channel.purge(limit=amount + 1)  # +1 to include the command message
    await ctx.send(f"Deleted {len(deleted) - 1} messages!", delete_after=3)

@bot.command(name='kick')
@commands.has_permissions(kick_members=True)
async def kick_member(ctx, member: discord.Member, *, reason="No reason provided"):
    """Kick a member (requires kick_members permission)"""
    try:
        await member.kick(reason=reason)
        embed = discord.Embed(title="Member Kicked", description=f"{member.mention} has been kicked.\nReason: {reason}", color=0xff4444)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("I don't have permission to kick this member.")
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

@bot.command(name='ban')
@commands.has_permissions(ban_members=True)
async def ban_member(ctx, member: discord.Member, *, reason="No reason provided"):
    """Ban a member (requires ban_members permission)"""
    try:
        await member.ban(reason=reason)
        embed = discord.Embed(title="Member Banned", description=f"{member.mention} has been banned.\nReason: {reason}", color=0xcc0000)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("I don't have permission to ban this member.")
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

@bot.command(name='mute')
@commands.has_permissions(manage_roles=True)
async def mute_member(ctx, member: discord.Member, duration: int = None, *, reason="No reason provided"):
    """Mute a member (duration in minutes, requires manage_roles permission)"""
    try:
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if not muted_role:
            muted_role = await ctx.guild.create_role(name="Muted")
            for channel in ctx.guild.channels:
                await channel.set_permissions(muted_role, send_messages=False, speak=False)
        await member.add_roles(muted_role, reason=reason)
        if duration:
            embed = discord.Embed(title="Member Muted", description=f"{member.mention} has been muted for {duration} minutes.\nReason: {reason}", color=0xffa500)
            await ctx.send(embed=embed)
            await asyncio.sleep(duration * 60)
            await member.remove_roles(muted_role)
            await ctx.send(f"{member.mention} has been automatically unmuted.")
        else:
            embed = discord.Embed(title="Member Muted", description=f"{member.mention} has been muted indefinitely.\nReason: {reason}", color=0xffa500)
            await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("I don't have permission to mute this member.")
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

@bot.command(name='unmute')
@commands.has_permissions(manage_roles=True)
async def unmute_member(ctx, member: discord.Member):
    """Unmute a member (requires manage_roles permission)"""
    try:
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if muted_role and muted_role in member.roles:
            await member.remove_roles(muted_role)
            await ctx.send(f"{member.mention} has been unmuted.")
        else:
            await ctx.send("This member is not muted.")
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

@bot.command(name='slowmode')
@commands.has_permissions(manage_channels=True)
async def slowmode(ctx, seconds: int = 0):
    """Set slowmode for the channel (0 to disable, requires manage_channels permission)"""
    try:
        await ctx.channel.edit(slowmode_delay=seconds)
        if seconds == 0:
            await ctx.send("Slowmode disabled!")
        else:
            await ctx.send(f"Slowmode set to {seconds} seconds!")
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

@bot.command(name='avatar')
async def avatar(ctx, member: discord.Member = None):
    """Get a member's avatar"""
    if member is None:
        member = ctx.author
    embed = discord.Embed(title=f"{member.display_name}'s Avatar", color=member.color)
    avatar_url = member.avatar.url if member.avatar else member.default_avatar.url
    embed.set_image(url=avatar_url)
    embed.add_field(name="Direct Link", value=f"[Click Here]({avatar_url})", inline=False)
    await ctx.send(embed=embed)

@bot.command(name='choose')
async def choose(ctx, *, choices):
    """Choose randomly from a list (separate with commas)"""
    choice_list = [choice.strip() for choice in choices.split(',')]
    if len(choice_list) < 2:
        await ctx.send("Please provide at least 2 choices separated by commas!")
        return
    chosen = random.choice(choice_list)
    embed = discord.Embed(title="🎯 Random Choice", description=f"I choose: **{chosen}**", color=0x00ff00)
    embed.add_field(name="Options", value=", ".join(choice_list), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='weather')
async def weather(ctx, *, city=None):
    """Get weather info (placeholder - you'd need a weather API)"""
    if not city:
        await ctx.send("Please specify a city! Example: `!weather New York`")
        return
    embed = discord.Embed(title=f"🌤️ Weather in {city}", description="This is a placeholder. To make this work, you need to:\n1. Get an API key from OpenWeatherMap\n2. Install the `requests` library\n3. Replace this placeholder with actual API calls", color=0x87ceeb)
    await ctx.send(embed=embed)

@bot.command(name='math')
async def calculate(ctx, *, expression):
    """Calculate a math expression"""
    try:
        allowed_chars = set('0123456789+-*/.() ')
        if not all(c in allowed_chars for c in expression):
            await ctx.send("Only basic math operations are allowed (+, -, *, /, parentheses)")
            return
        result = eval(expression)
        embed = discord.Embed(title="🧮 Calculator", description=f"**{expression}** = **{result}**", color=0x0099ff)
        await ctx.send(embed=embed)
    except ZeroDivisionError:
        await ctx.send("Cannot divide by zero!")
    except Exception:
        await ctx.send("Invalid mathematical expression!")

@bot.command(name='say')
@commands.has_permissions(manage_messages=True)
async def say(ctx, *, message):
    """Make the bot say something (requires manage_messages permission)"""
    await ctx.message.delete()
    await ctx.send(message)

@bot.command(name='embed')
@commands.has_permissions(manage_messages=True)
async def create_embed(ctx, title, *, description):
    """Create a custom embed (requires manage_messages permission)"""
    embed = discord.Embed(title=title, description=description, color=random.randint(0, 0xffffff))
    embed.set_footer(text=f"Created by {ctx.author.display_name}")
    await ctx.send(embed=embed)

@bot.command(name='nitro')
async def fake_nitro(ctx):
    """Fun fake nitro command"""
    embed = discord.Embed(title="🎉 Congratulations!", description="You've won... absolutely nothing! This is a fake nitro command 😄", color=0xff69b4)
    await ctx.send(embed=embed)

@bot.command(name='joke')
async def random_joke(ctx):
    """Get a random joke"""
    jokes = [
        "Why don't scientists trust atoms? Because they make up everything!",
        "Why did the scarecrow win an award? He was outstanding in his field!",
        "Why don't eggs tell jokes? They'd crack each other up!",
        "What do you call a fake noodle? An impasta!",
        "Why did the coffee file a police report? It got mugged!",
        "What's the best thing about Switzerland? I don't know, but the flag is a big plus!",
        "Why can't a bicycle stand up by itself? It's two-tired!",
        "What do you call a bear with no teeth? A gummy bear!",
        "Why don't skeletons fight each other? They don't have the guts!",
        "What did the ocean say to the beach? Nothing, it just waved!"
    ]
    embed = discord.Embed(title="😂 Random Joke", description=random.choice(jokes), color=0xffff00)
    await ctx.send(embed=embed)

@bot.command(name='rps')
async def rock_paper_scissors(ctx, choice=None):
    """Play rock paper scissors with the bot"""
    if not choice:
        await ctx.send("Choose rock, paper, or scissors! Example: `!rps rock`")
        return
    choice = choice.lower()
    if choice not in ['rock', 'paper', 'scissors']:
        await ctx.send("Invalid choice! Choose rock, paper, or scissors.")
        return
    bot_choice = random.choice(['rock', 'paper', 'scissors'])
    if choice == bot_choice:
        result = "It's a tie!"
        color = 0xffff00
    elif (choice == 'rock' and bot_choice == 'scissors') or (choice == 'paper' and bot_choice == 'rock') or (choice == 'scissors' and bot_choice == 'paper'):
        result = "You win!"
        color = 0x00ff00
    else:
        result = "I win!"
        color = 0xff0000
    embed = discord.Embed(title="🪨📄✂️ Rock Paper Scissors", description=f"You chose: **{choice}**\nI chose: **{bot_choice}**\n\n**{result}**", color=color)
    await ctx.send(embed=embed)

@bot.command(name='password')
async def generate_password(ctx, length: int = 12):
    """Generate a random password"""
    if length < 4 or length > 50:
        await ctx.send("Password length must be between 4 and 50 characters!")
        return
    import string
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(random.choice(characters) for _ in range(length))
    try:
        await ctx.author.send(f"🔐 **Your generated password:** `{password}`")
        await ctx.send("Password sent to your DMs! 📨")
    except discord.Forbidden:
        await ctx.send("I couldn't send you a DM! Please enable DMs from server members.")

@bot.command(name='stats')
async def bot_stats(ctx):
    """Get bot statistics"""
    embed = discord.Embed(title="📊 Bot Statistics", color=0x9932cc)
    embed.add_field(name="Servers", value=len(bot.guilds), inline=True)
    embed.add_field(name="Users", value=len(set(bot.get_all_members())), inline=True)
    embed.add_field(name="Commands", value=len(bot.commands), inline=True)
    embed.add_field(name="Latency", value=f"{round(bot.latency * 1000)}ms", inline=True)
    embed.add_field(name="Python Version", value=f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}", inline=True)
    embed.add_field(name="Discord.py Version", value=discord.__version__, inline=True)
    await ctx.send(embed=embed)

# -------------------------
# Error handling
# -------------------------
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("Command not found! Use `!help` to see available commands.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"Missing required argument! Use `!help {ctx.command}` for usage info.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command!")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Invalid argument provided!")
    else:
        await ctx.send("An error occurred while processing the command.")
        print(f"Error: {error}")

# -------------------------
# Run the bot
# -------------------------
if __name__ == "__main__":
    try:
        token = os.getenv('DISCORD_BOT_TOKEN') or "MTQwMzUzNTgwOTQ3MDI2NzM5Mw.GmF4vh.YJmus3Vd85pQRQv5kKtEZpdrVbNtt88veyTGSk"
        if token == "YOUR_BOT_TOKEN_HERE":
            print("Please set your bot token in the DISCORD_BOT_TOKEN environment variable (recommended) or replace YOUR_BOT_TOKEN_HERE in the script.")
            exit(1)
        bot.run(token)
    except discord.LoginFailure:
        print("Invalid bot token! Please check your token and try again.")
    except discord.HTTPException as e:
        print(f"HTTP error occurred: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()

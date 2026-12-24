import random
import re
import difflib
from datetime import datetime

BOT_NAME = "codezzz"
EXIT_COMMANDS = {"bye", "exit", "quit", "goodbye"}
FALLBACK_REPLIES = [
    "I do not understand. Type 'help' to see what I can answer.",
    "Hmm, that's outside my rules. Try 'help' for ideas.",
    "I'm a rule-based bot, so I only know what I was taught. Type 'help'.",
]

memory = {"name": None}


def tell_time():
    return "It's " + datetime.now().strftime("%I:%M %p") + " right now."


def tell_date():
    return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."


def tell_name():
    if memory["name"]:
        return f"Your name is {memory['name']}."
    return "I don't know your name yet. Tell me: 'my name is ...'"


INTENTS = {
    "greeting": {
        "triggers": ["hello", "hi", "hey", "good morning", "good evening"],
        "replies": ["Hi there! How can I help you?", "Hello! Nice to see you.",
                    "Hey! What's on your mind?"],
    },
    "how_are_you": {
        "triggers": ["how are you", "how are you doing", "whats up"],
        "replies": ["I'm just code, but I'm running perfectly. Thanks for asking!",
                    "All systems operational!"],
    },
    "bot_name": {
        "triggers": ["what is your name", "who are you", "your name"],
        "replies": [f"I'm {BOT_NAME}, a rule-based chatbot built at DecodeLabs."],
    },
    "creator": {
        "triggers": ["who made you", "who built you", "who created you"],
        "replies": ["An AI intern at DecodeLabs built me as Project 1."],
    },
    "abilities": {
        "triggers": ["what can you do", "help"],
        "replies": ["Try: hello | how are you | what is your name | my name is <name> | "
                    "what is my name | time | date | tell me a joke | calc 12 * 4 | bye"],
    },
    "joke": {
        "triggers": ["tell me a joke", "joke", "make me laugh"],
        "replies": ["Why do programmers prefer dark mode? Because light attracts bugs!",
                    "There are 10 kinds of people: those who understand binary and those who don't.",
                    "A SQL query walks into a bar, sees two tables and asks: 'Can I join you?'"],
    },
    "thanks": {
        "triggers": ["thanks", "thank you", "thx"],
        "replies": ["You're welcome!", "Happy to help!"],
    },
    "time": {"triggers": ["time", "what time is it"], "replies": tell_time},
    "date": {"triggers": ["date", "what is the date", "what day is it"], "replies": tell_date},
    "my_name": {"triggers": ["what is my name", "who am i"], "replies": tell_name},
}

RESPONSES = {}
for intent in INTENTS.values():
    for phrase in intent["triggers"]:
        RESPONSES[phrase] = intent["replies"]


def sanitize(text: str) -> str:
    cleaned = text.lower().strip()
    cleaned = re.sub(r"[^\w\s+\-*/.]", "", cleaned)
    return " ".join(cleaned.split())


CALC_PATTERN = re.compile(r"^(?:calc|calculate)\s+(-?\d+(?:\.\d+)?)\s*([+\-*/x])\s*(-?\d+(?:\.\d+)?)$")
NAME_PATTERN = re.compile(r"^(?:my name is|i am|im|call me)\s+([a-z]+)$")


def calculate(a, op, b):
    a, b = float(a), float(b)
    if op == "+":
        result = a + b
    elif op == "-":
        result = a - b
    elif op in ("*", "x"):
        result = a * b
    else:
        if b == 0:
            return "I can't divide by zero!"
        result = a / b
    return f"The answer is {result:g}."


def get_reply(user_input: str) -> str:
    name_match = NAME_PATTERN.match(user_input)
    if name_match:
        memory["name"] = name_match.group(1).capitalize()
        return f"Nice to meet you, {memory['name']}!"

    calc_match = CALC_PATTERN.match(user_input)
    if calc_match:
        return calculate(*calc_match.groups())

    reply = RESPONSES.get(user_input)

    if reply is None:
        close = difflib.get_close_matches(user_input, RESPONSES.keys(), n=1, cutoff=0.8)
        if close:
            reply = RESPONSES[close[0]]

    if callable(reply):
        return reply()
    if isinstance(reply, list):
        return random.choice(reply)
    if isinstance(reply, str):
        return reply

    return random.choice(FALLBACK_REPLIES)


def save_log(log):
    with open("chat_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log))


def main():
    log = []
    greeting = f"{BOT_NAME}: Hello! I'm {BOT_NAME}. Type 'help' for options or 'bye' to exit."
    print(greeting)
    log.append(greeting)

    while True:
        try:
            raw = input("You: ")
        except (KeyboardInterrupt, EOFError):
            print(f"\n{BOT_NAME}: Goodbye!")
            break

        user_input = sanitize(raw)
        log.append(f"You: {raw}")

        if user_input == "":
            print(f"{BOT_NAME}: Please type something.")
            continue

        if user_input in EXIT_COMMANDS:
            who = f", {memory['name']}" if memory["name"] else ""
            farewell = f"{BOT_NAME}: Goodbye{who}! Have a great day."
            print(farewell)
            log.append(farewell)
            break

        reply = f"{BOT_NAME}: {get_reply(user_input)}"
        print(reply)
        log.append(reply)

    save_log(log)


if __name__ == "__main__":
    main()
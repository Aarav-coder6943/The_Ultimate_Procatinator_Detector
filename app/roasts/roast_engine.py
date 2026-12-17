import random
from typing import Optional


class RoastEngine:
    def __init__(self):
        self.roasts = {
            "productivity": [
                "Productivity levels nominal. Keep cooking.",
                "The machine is impressed. Don't let it go to your head.",
                "You're doing great. The AI is slightly jealous.",
                "Productivity detected. Must be a glitch.",
                "The numbers are looking good. Suspiciously good.",
                "You have achieved what scientists call 'being productive'.",
                "The algorithm approves. For now.",
                "Excellent work. The procrastination detector is confused.",
                "Your future self would be proud. Maybe.",
                "Even the particles on screen are impressed.",
            ],
            "mild_concern": [
                "The sensors detect a slight drift towards procrastination.",
                "I'm not saying you're procrastinating, but my sensors are.",
                "We're in the grey area. The very suspicious grey area.",
                "The algorithm has trust issues now.",
                "This is the digital equivalent of staring at the ceiling.",
                "The numbers don't lie. And neither do I.",
                "We're monitoring the situation. Closely.",
                "The dashboard is getting anxious.",
                "The procrastination radar is pinging.",
                "Your focus has left the building.",
            ],
            "moderate_concern": [
                "Interesting. You have opened this application {count} times in {time}.",
                "That was not a break. That was a side quest.",
                "The procrastination levels are... noteworthy.",
                "I see you've chosen chaos today.",
                "Your productivity has left the chat.",
                "At this point, the procrastination is becoming a career.",
                "Respectfully, what are we doing?",
                "The CPU is working harder than you are. And it's judging you.",
                "The algorithm has entered its concerned parent phase.",
                "You're speedrunning bad decisions.",
            ],
            "high_concern": [
                "Bro is speedrunning indecision.",
                "Your procrastination score just set a new personal best.",
                "This was supposed to be a five-minute break.",
                "The dashboard is crying. I'm not, but the dashboard is.",
                "We've entered the danger zone. Again.",
                "The procrastination detector needs a break. Ironically.",
                "Alert: You are becoming one with the procrastination.",
                "The evidence is mounting. The case is strong.",
                "Even the particles are slowing down in sympathy.",
                "You are what the algorithm would call 'absolutely cooked'.",
            ],
            "critical": [
                "ABSOLUTELY COOKED. Send help.",
                "We have reached peak procrastination. Congratulations?",
                "The score is so high it needs its own zip code.",
                "At this point, you ARE the procrastination.",
                "The detector has given up. Just kidding. But seriously.",
                "Your procrastination is legendary. Write a book about it.",
                "Even the dark mode is getting darker.",
                "The particles are staging a protest.",
                "I would give you a motivational speech, but I'm a program.",
                "This is a cry for help. From your productivity.",
            ],
            "idle": [
                "The user appears to have entered a philosophical state.",
                "Are you there? The sensors detect... nothing.",
                "The void stares back. And so does this dashboard.",
                "Idle detected. Contemplating the meaning of productivity?",
                "The screensaver could learn a thing or two from you.",
                "You've been idle longer than my motivation on Monday.",
                "The computer is wondering if you forgot about it.",
                "Activity levels: None. Vibes: Immaculate.",
                "The silence is deafening. And so is your procrastination score.",
                "I see you've mastered the art of doing nothing.",
            ],
            "switching": [
                "App switching detected. Choose a path, young padawan.",
                "The indecision is strong with this one.",
                "You've switched apps more times than I've switched variables.",
                "Pick one. Any one. Please.",
                "The dashboard is getting whiplash.",
                "Your application history looks like a roller coaster.",
                "The 'Alt+Tab' key is filing for workers' comp.",
                "Make up your mind. I believe in you. Sort of.",
                "The algorithm recommends... picking something. Anything.",
                "You are a digital butterfly. Beautiful but unfocused.",
            ],
            "return_to_productivity": [
                "Welcome back, prodigal productivity.",
                "The redemption arc begins.",
                "The sensors detect... responsible behavior? Unprecedented.",
                "You have returned to the light. Well done.",
                "The algorithm sheds a single digital tear of joy.",
                "Productive activity resumed. The dashboard is relieved.",
                "Look at you, being all productive. I'm proud. Don't tell anyone.",
                "The comeback is always stronger than the setback.",
                "Your productivity just went from 0 to 1. Respect.",
                "The trajectory has changed. For the better.",
            ],
            "first_launch": [
                "Welcome to The Ultimate Procrastination Detector.",
                "Initializing judgment protocols...",
                "The dashboard is ready. Are you?",
                "Let's see what we're working with here.",
                "All systems nominal. Your procrastination starts now.",
                "Calibrating roasting algorithms... Done.",
                "The detector has arrived. And so has the judgment.",
                "Loading witty comments... Please hold.",
                "System online. Procrastination analysis: Pending.",
                "Ready to judge your productivity. Gently.",
            ],
        }

    def get_roast(self, category: str, **kwargs) -> str:
        options = self.roasts.get(category, self.roasts["mild_concern"])
        roast = random.choice(options)
        try:
            return roast.format(**kwargs)
        except (KeyError, IndexError):
            return roast

    def get_context_roast(self, score: int, snapshot, event_type: Optional[str] = None, **kwargs) -> str:
        if event_type == "first_launch":
            return self.get_roast("first_launch")

        if snapshot and snapshot.idle_seconds > 300:
            return self.get_roast("idle")

        if event_type == "return_to_productive":
            return self.get_roast("return_to_productivity")

        if event_type == "rapid_switching":
            count = kwargs.get("switch_count", "many")
            return self.get_roast("switching", count=count)

        if score < 25:
            return self.get_roast("productivity")
        elif score < 45:
            return self.get_roast("mild_concern")
        elif score < 65:
            return self.get_roast("moderate_concern")
        elif score < 85:
            return self.get_roast("high_concern")
        else:
            return self.get_roast("critical")

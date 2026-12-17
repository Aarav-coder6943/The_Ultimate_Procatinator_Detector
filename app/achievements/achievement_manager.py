import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Achievement:
    id: str
    name: str
    description: str
    icon: str
    condition: str
    unlocked: bool = False
    unlocked_at: Optional[float] = None


class AchievementManager:
    def __init__(self):
        self.achievements: dict[str, Achievement] = {}
        self._define_achievements()

    def _define_achievements(self):
        defs = [
            Achievement(
                id="first_offense",
                name="First Offense",
                description="Opened an entertainment application for the first time.",
                icon="🎭",
                condition="first_entertainment",
            ),
            Achievement(
                id="just_five_minutes",
                name="Just Five Minutes",
                description="Spent 5+ minutes procrastinating.",
                icon="⏰",
                condition="procrastinate_5min",
            ),
            Achievement(
                id="professional_procrastinator",
                name="Professional Procrastinator",
                description="Spent 30+ minutes avoiding work.",
                icon="🏆",
                condition="procrastinate_30min",
            ),
            Achievement(
                id="browser_acrobat",
                name="Browser Acrobat",
                description="Switched between applications 25 times.",
                icon="🎪",
                condition="switch_25",
            ),
            Achievement(
                id="touch_grass",
                name="Touch Grass",
                description="Stayed away from entertainment apps for 20 minutes.",
                icon="🌿",
                condition="no_entertainment_20min",
            ),
            Achievement(
                id="redemption_arc",
                name="Redemption Arc",
                description="Returned to productive activity after a high procrastination score.",
                icon="🦅",
                condition="redemption",
            ),
            Achievement(
                id="absolute_cinema",
                name="Absolute Cinema",
                description="Reached a procrastination score of 100.",
                icon="🎬",
                condition="score_100",
            ),
            Achievement(
                id="speed_demon",
                name="Speed Demon",
                description="Switched 10 times in under a minute.",
                icon="⚡",
                condition="rapid_fire",
            ),
            Achievement(
                id="zen_master",
                name="Zen Master",
                description="Kept productivity score below 20 for 15 minutes.",
                icon="🧘",
                condition="zen_streak",
            ),
            Achievement(
                id="overclocker",
                name="Overclocker",
                description="CPU usage hit 90% while procrastinating.",
                icon="🔥",
                condition="high_cpu_procrastinate",
            ),
            Achievement(
                id="night_owl",
                name="Night Owl",
                description="Used the app after midnight.",
                icon="🦉",
                condition="night_usage",
            ),
            Achievement(
                id="data_nerd",
                name="Data Nerd",
                description="Collected 100 activity events.",
                icon="📊",
                condition="events_100",
            ),
            Achievement(
                id="commitment_issues",
                name="Commitment Issues",
                description="Switched apps 50 times total.",
                icon="💔",
                condition="total_switches_50",
            ),
            Achievement(
                id="the_comeback",
                name="The Comeback",
                description="Score dropped 40 points in under 5 minutes.",
                icon="📈",
                condition="big_recovery",
            ),
            Achievement(
                id="absolutely_cooked_3x",
                name="Triple Cooked",
                description="Hit ABSOLUTELY COOKED status 3 times in one session.",
                icon="🍳",
                condition="cooked_3x",
            ),
        ]
        for a in defs:
            self.achievements[a.id] = a

    def unlock(self, achievement_id: str) -> Optional[Achievement]:
        a = self.achievements.get(achievement_id)
        if a and not a.unlocked:
            a.unlocked = True
            a.unlocked_at = time.time()
            return a
        return None

    def get_unlocked(self) -> list[Achievement]:
        return [a for a in self.achievements.values() if a.unlocked]

    def get_all(self) -> list[Achievement]:
        return list(self.achievements.values())

    def check_achievements(self, context: dict) -> list[Achievement]:
        newly_unlocked = []
        events_count = context.get("events_count", 0)
        switches = context.get("total_switches", 0)
        ent_time = context.get("entertainment_time_minutes", 0)
        prod_time = context.get("productive_time_minutes", 0)
        score = context.get("current_score", 0)
        peak_score = context.get("peak_score", 0)
        cpu = context.get("cpu_percent", 0)
        category = context.get("category", "")
        switched_recently = context.get("switched_recently", False)
        high_score_seen = context.get("high_score_seen", False)
        first_ent = context.get("first_entertainment", False)
        hour = context.get("hour", 12)
        score_drop = context.get("score_drop_in_5min", 0)
        cooked_count = context.get("cooked_count", 0)
        switch_count_recent = context.get("switch_count_recent", 0)

        checks = [
            ("first_offense", first_ent),
            ("just_five_minutes", ent_time >= 5),
            ("professional_procrastinator", ent_time >= 30),
            ("browser_acrobat", switches >= 25),
            ("touch_grass", prod_time >= 20 and ent_time < 1),
            ("redemption_arc", high_score_seen and category == "productive"),
            ("absolute_cinema", peak_score >= 100),
            ("speed_demon", switch_count_recent >= 10),
            ("zen_master", score < 20 and prod_time >= 15),
            ("overclocker", cpu > 90 and category == "entertainment"),
            ("night_owl", hour >= 0 and hour < 5),
            ("data_nerd", events_count >= 100),
            ("commitment_issues", switches >= 50),
            ("the_comeback", score_drop >= 40),
            ("absolutely_cooked_3x", cooked_count >= 3),
        ]

        for ach_id, condition in checks:
            if condition:
                result = self.unlock(ach_id)
                if result:
                    newly_unlocked.append(result)

        return newly_unlocked

    def load_unlocked(self, unlocked_ids: list[str]):
        for aid in unlocked_ids:
            a = self.achievements.get(aid)
            if a:
                a.unlocked = True

    def get_unlocked_ids(self) -> list[str]:
        return [a.id for a in self.achievements.values() if a.unlocked]

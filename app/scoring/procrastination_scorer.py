import time
from dataclasses import dataclass
from enum import Enum


class StatusLevel(Enum):
    PRODUCTIVE = "PRODUCTIVE"
    QUESTIONABLE = "QUESTIONABLE"
    SUSPICIOUS = "SUSPICIOUS"
    ABSOLUTELY_COOKED = "ABSOLUTELY COOKED"


@dataclass
class ScoreResult:
    score: int
    status: StatusLevel
    factors: dict
    message: str


class ProcrastinationScorer:
    def __init__(self, config):
        self.config = config
        self.current_score = 0
        self.target_score = 0
        self.score_history: list[tuple[float, int]] = []
        self.consecutive_productive_time = 0
        self.consecutive_entertainment_time = 0
        self.last_category = "unknown"
        self.last_category_time = 0
        self.peak_score = 0
        self.total_productive_time = 0
        self.total_entertainment_time = 0

    def calculate_score(self, snapshot) -> ScoreResult:
        factors = {}
        raw_score = 0

        if snapshot.category == "entertainment":
            raw_score += 15
            factors["entertainment_app"] = 15
            self.consecutive_entertainment_time += 2
            self.consecutive_productive_time = 0
        elif snapshot.category == "productive":
            raw_score -= 10
            factors["productive_app"] = -10
            self.consecutive_productive_time += 2
            self.consecutive_entertainment_time = 0
        else:
            raw_score += 2
            factors["unknown_app"] = 2

        switches = self.config.detection.max_switches_in_window
        actual_switches = getattr(self, '_last_switch_count', 0)
        if actual_switches > switches:
            over = actual_switches - switches
            penalty = min(over * 5, 25)
            raw_score += penalty
            factors["rapid_switching"] = penalty

        idle = snapshot.idle_seconds
        threshold = self.config.detection.idle_threshold_seconds
        if idle > threshold:
            idle_penalty = min(int((idle - threshold) / 30) * 3, 20)
            raw_score += idle_penalty
            factors["idle_time"] = idle_penalty

        if self.consecutive_entertainment_time > 0:
            ent_minutes = self.consecutive_entertainment_time / 60
            if ent_minutes > 15:
                bonus = min(int(ent_minutes * 2), 30)
                raw_score += bonus
                factors["extended_entertainment"] = bonus
            elif ent_minutes > 5:
                bonus = min(int(ent_minutes), 15)
                raw_score += bonus
                factors["entertainment_session"] = bonus

        if self.consecutive_productive_time > 10:
            reduction = min(int(self.consecutive_productive_time / 3), 20)
            raw_score -= reduction
            factors["productive_streak"] = -reduction

        self.target_score = max(0, min(100, raw_score + 50))

        diff = self.target_score - self.current_score
        if abs(diff) > 1:
            self.current_score += diff * 0.15
        else:
            self.current_score = self.target_score

        self.current_score = max(0, min(100, self.current_score))
        score_int = int(self.current_score)

        self.score_history.append((time.time(), score_int))
        if len(self.score_history) > 1000:
            self.score_history = self.score_history[-500:]

        if score_int > self.peak_score:
            self.peak_score = score_int

        status = self._get_status(score_int)
        message = self._get_status_message(score_int, factors, snapshot)

        self.last_category = snapshot.category

        return ScoreResult(
            score=score_int,
            status=status,
            factors=factors,
            message=message,
        )

    def update_switch_count(self, count: int):
        self._last_switch_count = count

    def _get_status(self, score: int) -> StatusLevel:
        if score < 30:
            return StatusLevel.PRODUCTIVE
        elif score < 55:
            return StatusLevel.QUESTIONABLE
        elif score < 80:
            return StatusLevel.SUSPICIOUS
        else:
            return StatusLevel.ABSOLUTELY_COOKED

    def _get_status_message(self, score: int, factors: dict, snapshot) -> str:
        if score < 20:
            return "Productivity levels nominal. Keep it up, champion."
        elif score < 40:
            return "Mild fluctuations detected. Stay focused."
        elif score < 55:
            return "We're entering questionable territory."
        elif score < 70:
            return "The procrastination sensors are warming up."
        elif score < 85:
            return "Alert: Procrastination levels are elevated."
        else:
            return "CRITICAL: All procrastination indicators maxed out."

    def get_average_score(self) -> float:
        if not self.score_history:
            return 0
        scores = [s for _, s in self.score_history]
        return sum(scores) / len(scores)

    def get_trend(self, seconds: int = 300) -> str:
        now = time.time()
        recent = [s for t, s in self.score_history if now - t < seconds]
        if len(recent) < 2:
            return "stable"
        old_avg = sum(recent[:len(recent)//2]) / max(len(recent)//2, 1)
        new_avg = sum(recent[len(recent)//2:]) / max(len(recent)//2, 1)
        if new_avg > old_avg + 5:
            return "rising"
        elif new_avg < old_avg - 5:
            return "falling"
        return "stable"

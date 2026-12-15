"""Smart Typing Ergonomics Advisor - pure stdlib demo."""
from dataclasses import dataclass


@dataclass
class TypingSession:
    minutes: float
    characters_typed: int
    errors: int
    longest_stretch_min: float
    backspaces: int = 0

    @property
    def gross_wpm(self):
        words = self.characters_typed / 5
        return words / self.minutes if self.minutes else 0.0

    @property
    def accuracy(self):
        if not self.characters_typed:
            return 100.0
        return max(0.0, (1 - self.errors / self.characters_typed) * 100)

    @property
    def net_wpm(self):
        return self.gross_wpm * self.accuracy / 100

    @property
    def error_rate_per_min(self):
        return self.errors / self.minutes if self.minutes else 0.0

    @property
    def correction_ratio(self):
        return self.backspaces / self.characters_typed if self.characters_typed else 0.0


def strain_score(session):
    """0-100 risk score: long stretches and error tension raise it."""
    stretch = min(session.longest_stretch_min / 90, 1.0) * 45
    duration = min(session.minutes / 240, 1.0) * 25
    tension = min(session.error_rate_per_min / 6, 1.0) * 20
    corrections = min(session.correction_ratio / 0.15, 1.0) * 10
    return round(stretch + duration + tension + corrections, 1)


def strain_label(score):
    if score >= 70:
        return "HIGH - change habits now"
    if score >= 45:
        return "MODERATE - add breaks"
    if score >= 25:
        return "LOW - mostly healthy"
    return "EXCELLENT - keep it up"


def break_plan(session):
    """Microbreak every 25 min, longer break every 2 hours."""
    micros = int(session.minutes // 25)
    long_breaks = int(session.minutes // 120)
    return {
        "microbreaks_30s": micros,
        "long_breaks_10min": long_breaks,
        "total_break_minutes": round(micros * 0.5 + long_breaks * 10, 1),
        "eye_rule": "every 20 min look 20 feet away for 20 seconds",
    }


@dataclass
class Workstation:
    screen_at_eye_level: bool
    elbows_at_90_degrees: bool
    feet_flat_on_floor: bool
    wrists_straight: bool
    chair_supports_back: bool
    screen_distance_cm: float
    lighting_no_glare: bool

    def checklist(self):
        return [
            ("Screen top at eye level", self.screen_at_eye_level),
            ("Elbows bent about 90 degrees", self.elbows_at_90_degrees),
            ("Feet flat on the floor", self.feet_flat_on_floor),
            ("Wrists straight, not bent up", self.wrists_straight),
            ("Chair supports lower back", self.chair_supports_back),
            ("Screen 50-70 cm away", 50 <= self.screen_distance_cm <= 70),
            ("No glare on screen", self.lighting_no_glare),
        ]

    @property
    def score_percent(self):
        items = self.checklist()
        return sum(1 for _, ok in items if ok) / len(items) * 100

    def fixes(self):
        return [name for name, ok in self.checklist() if not ok]


def advice(session, workstation):
    tips = []
    if session.longest_stretch_min > 45:
        tips.append(f"You typed {session.longest_stretch_min:.0f} min without a break - "
                    "set a 25-minute timer and stand up between rounds.")
    if session.accuracy < 92:
        tips.append("Accuracy under 92%: slow down 10% - fewer corrections means less wrist strain.")
    if session.correction_ratio > 0.08:
        tips.append("Lots of backspacing detected - practice accuracy drills for 10 min/day.")
    if session.net_wpm > 70 and strain_score(session) > 45:
        tips.append("Fast typing plus long sessions is the risky combo - schedule breaks, not speed.")
    for fix in workstation.fixes():
        tips.append(f"Workstation fix: {fix}.")
    if not tips:
        tips.append("Great setup and habits - keep the same routine.")
    return tips


def main():
    sessions = {
        "Morning coding": TypingSession(120, 24000, 720, 55, backspaces=1500),
        "Essay writing": TypingSession(60, 9000, 270, 30, backspaces=420),
        "Marathon gaming chat": TypingSession(210, 31500, 2520, 95, backspaces=3900),
    }
    workstation = Workstation(True, True, False, False, True, 62, True)
    for name, session in sessions.items():
        score = strain_score(session)
        print(f"\n{name}")
        print(f"  gross {session.gross_wpm:.1f} WPM, net {session.net_wpm:.1f} WPM, "
              f"accuracy {session.accuracy:.1f}%")
        print(f"  strain risk: {score}/100 ({strain_label(score)})")
        plan = break_plan(session)
        print(f"  break plan: {plan['microbreaks_30s']} microbreaks, "
              f"{plan['long_breaks_10min']} long breaks "
              f"({plan['total_break_minutes']} min total); {plan['eye_rule']}")
    print(f"\nWorkstation score: {workstation.score_percent:.0f}%")
    for name, ok in workstation.checklist():
        print(f"  [{'OK' if ok else 'FIX'}] {name}")
    print("\nPersonalized advice (worst session):")
    for tip in advice(sessions["Marathon gaming chat"], workstation):
        print(f"  - {tip}")


if __name__ == "__main__":
    main()

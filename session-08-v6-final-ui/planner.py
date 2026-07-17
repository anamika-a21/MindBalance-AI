from __future__ import annotations

from ai_service import generate_text

PLANNER_SYSTEM = """
You create realistic student study-and-wellness schedules.

Rules:
- Protect the requested sleep duration.
- Include meals, transition time and short breaks.
- Keep study blocks between 25 and 45 minutes.
- Give extra attention to difficult subjects.
- Include at least one short relaxing activity.
- Leave buffer time.
- Do not schedule every minute.
- Do not provide medical advice.
- Return a clear Markdown timetable followed by three short practical tips.
"""


def create_study_plan(details: dict) -> str:
    prompt = f"""
Create a balanced study plan using these details:

Wake-up time: {details['wake_time']}
School or fixed commitments: {details['commitments']}
Available study time: {details['study_hours']} hours
Subjects: {details['subjects']}
Difficult subjects: {details['difficult_subjects']}
Deadlines: {details['deadlines']}
Preferred break: {details['break_minutes']} minutes
Sleep target: {details['sleep_hours']} hours
Exercise or movement: {details['movement_minutes']} minutes
Plan type: {details['plan_type']}
"""
    return generate_text(prompt, system_instruction=PLANNER_SYSTEM).text

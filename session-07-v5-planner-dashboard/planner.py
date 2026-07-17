
from ai_service import generate_text

PLANNER_SYSTEM = """
You create realistic student study-and-wellness schedules.

Rules:
- Protect requested sleep duration.
- Include meals and short breaks.
- Keep study blocks between 25 and 45 minutes.
- Give extra attention to difficult subjects.
- Include one relaxing activity.
- Leave buffer time.
- Do not overload the student.
- Return a Markdown timetable and three practical tips.
"""


def create_plan(details: dict) -> str:
    prompt = f"""
Create a balanced plan.

Wake-up: {details['wake_time']}
Commitments: {details['commitments']}
Study hours: {details['study_hours']}
Subjects: {details['subjects']}
Difficult subjects: {details['difficult_subjects']}
Deadlines: {details['deadlines']}
Break duration: {details['break_minutes']} minutes
Sleep target: {details['sleep_hours']} hours
Movement time: {details['movement_minutes']} minutes
Plan type: {details['plan_type']}
"""
    answer, _ = generate_text(prompt, PLANNER_SYSTEM)
    return answer

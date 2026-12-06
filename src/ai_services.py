
import json
import re
from src.groq_client import ask_ai


def parse_json_response(response):
    """Parse JSON safely, including responses with code fences."""

    cleaned = response.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(r"\s*```$", "", cleaned)

    # Try normal JSON parsing first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try extracting the JSON object
    start = cleaned.find("{")

    if start == -1:
        raise ValueError("No JSON object found in AI response.")

    decoder = json.JSONDecoder()

    try:
        result, _ = decoder.raw_decode(cleaned[start:])
        return result
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid AI JSON: {error}"
        ) from error


def generate_json(system_prompt, user_prompt):

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    last_error = None

    for attempt in range(2):

        try:
            if attempt == 1:
                messages.append({
                    "role": "user",
                    "content": (
                        "Your previous response was invalid JSON. "
                        "Generate the complete response again. "
                        "Return one valid JSON object only. "
                        "Do not omit commas, close all brackets, "
                        "and do not truncate the response."
                    )
                })

            response = ask_ai(
                messages,
                temperature=0.1,
                max_tokens=6000,
                json_mode=True
            )

            return parse_json_response(response)

        except (ValueError, json.JSONDecodeError) as error:
            last_error = error

    raise ValueError(
        f"Could not generate valid JSON after retries: {last_error}"
    )


def analyze_student(profile, scholarships):

    system_prompt = """
You are a professional scholarship advisor for Pakistani students.

Analyze the student's academic and financial readiness honestly.

Rules:
- Never guarantee scholarship selection.
- Never invent eligibility requirements.
- Distinguish eligibility from competitiveness.
- Identify missing information.
- Consider financial limitations.
- Do not invent selection probabilities.

Return one valid JSON object with:
{
  "readiness_score": 0,
  "readiness_level": "string",
  "academic_assessment": "string",
  "financial_assessment": "string",
  "strengths": [],
  "weaknesses": [],
  "suitable_countries": [],
  "recommended_actions": [],
  "important_warnings": []
}
"""

    return generate_json(
        system_prompt,
        json.dumps({
            "student": profile,
            "scholarship_catalog": scholarships
        }, ensure_ascii=False)
    )


def generate_roadmap(profile, scholarships):

    system_prompt = """
You are an experienced international scholarship advisor.

Create a realistic, personalized study-abroad roadmap.

Consider:
- Current education and semester.
- Expected graduation year.
- CGPA and CGPA scale.
- Financial limitations.
- Passport and IELTS status.
- Research experience.
- Target degree and countries.

Rules:
- Never guarantee scholarship selection.
- Do not invent scholarship deadlines.
- Use null for unknown target dates.
- Prioritize low-cost preparation.
- Give actionable tasks.
- Make tasks realistic for the student's education stage.

Return exactly one valid JSON object in this structure:

{
  "summary": "Personalized roadmap summary",
  "phases": [
    {
      "name": "Profile Preparation",
      "tasks": [
        {
          "task": "Task name",
          "description": "Practical instructions",
          "priority": "High",
          "target_date": null
        }
      ]
    },
    {
      "name": "Documentation",
      "tasks": []
    },
    {
      "name": "Scholarship Preparation",
      "tasks": []
    },
    {
      "name": "Applications",
      "tasks": []
    },
    {
      "name": "Selection and Departure",
      "tasks": []
    }
  ]
}

Requirements:
- Include all five phases.
- Include 3 to 5 practical tasks per phase.
- Priority must be High, Medium, or Low.
- Target dates must be YYYY-MM-DD or null.
- Do not use Markdown code fences.
- Ensure all strings are correctly escaped.
- Return valid JSON only.
"""

    user_prompt = json.dumps({
        "student": profile,
        "scholarships": scholarships
    }, ensure_ascii=False)

    return generate_json(system_prompt, user_prompt)


def chat_with_advisor(
    profile,
    scholarships,
    history,
    question
):

    system_prompt = f"""
You are Study Abroad AI, an honest scholarship advisor
helping Pakistani students.

STUDENT PROFILE:
{json.dumps(profile, ensure_ascii=False)}

SCHOLARSHIP DATABASE:
{json.dumps(scholarships, ensure_ascii=False)}

Rules:
1. Personalize answers using the student profile.
2. Never invent scholarship deadlines or requirements.
3. Identify unverified information.
4. Explain eligibility versus selection.
5. Prioritize fully funded opportunities.
6. Give practical next steps.
7. Never guarantee scholarships.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    messages.extend(history[-12:])

    messages.append({
        "role": "user",
        "content": question
    })

    return ask_ai(
        messages,
        max_tokens=2500
    )

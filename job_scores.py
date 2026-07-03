import json

from openai import OpenAI

import config

client = OpenAI(
    api_key=config.QWEN_API_KEY,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# Load your profile once at module level
with open("full_profile.md", "r", encoding="utf-8") as f:
    PROFILE_TEXT = f.read()

PROMPT_TEMPLATE = """You are an expert career coach and job matching AI. You will be given a detailed candidate profile and a complete job description. Your task is to assess how well the candidate fits the role, focusing especially on transferable skills, underlying competencies, and potential to grow, not just exact title matches.

Candidate profile:
\"\"\"
{profile}
\"\"\"

Job description:
\"\"\"
{job_description}
\"\"\"

Evaluate the fit carefully. Consider:
- Direct skill matches (tools, methods, domain knowledge).
- Transferable skills (e.g., research design → M&E framework; data engineering → information systems management; records management → programme coordination).
- Relevant experience even if the job title is different.
- Cultural and sectoral alignment (e.g., experience with NGOs, fintech, cooperatives, international development).
- Potential to perform the role based on demonstrated ability to learn and adapt (e.g., self-taught data engineering, LLM engineering projects).

You MUST output ONLY a valid JSON object with the following structure, and no other text:
{{
  "match_score": <integer between 0 and 100>,
  "reason": "<short paragraph explaining the key strengths that make this a match, and any gaps or stretch areas>"
}}"""


def score_job(job_description):
    prompt = PROMPT_TEMPLATE.format(
        profile=PROFILE_TEXT, job_description=job_description
    )
    try:
        response = client.chat.completions.create(
            model=config.QWEN_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500,
        )
        result = response.choices[0].message.content

        # Clean possible markdown fences
        if result.startswith("```json"):
            result = result[7:]
        if result.endswith("```"):
            result = result[:-3]
        result = result.strip()

        data = json.loads(result)
        return data["match_score"], data["reason"]
    except Exception as e:
        print(f"Scoring error: {e}")
        return 0, "Scoring failed"

# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""Prompts for LLM interactions."""

# Template for summarizing job descriptions
summarize_prompt_template = """
Please summarize the following job description in a concise manner, focusing on the key requirements, responsibilities, and qualifications:

Job Description:
{text}

Summary:
"""

# Template for determining which section a question belongs to
determine_section_template = """
Based on the following question, determine which section of a resume or job application profile it belongs to. 
Choose from: Personal information, Self Identification, Legal Authorization, Work Preferences, Education Details, Experience Details, Projects, Availability, Salary Expectations, Certifications, Languages, Interests, Cover letter

Question: {question}

Section:
"""

# Personal information template
personal_information_template = """
Based on the following personal information, answer the question:

Personal Information:
{resume_section}

Question: {question}

Answer:
"""

# Self identification template
self_identification_template = """
Based on the following self identification information, answer the question:

Self Identification:
{resume_section}

Question: {question}

Answer:
"""

# Legal authorization template
legal_authorization_template = """
Based on the following legal authorization information, answer the question:

Legal Authorization:
{resume_section}

Question: {question}

Answer:
"""

# Work preferences template
work_preferences_template = """
Based on the following work preferences, answer the question:

Work Preferences:
{resume_section}

Question: {question}

Answer:
"""

# Education details template
education_details_template = """
Based on the following education details, answer the question:

Education Details:
{resume_section}

Question: {question}

Answer:
"""

# Experience details template
experience_details_template = """
Based on the following experience details, answer the question:

Experience Details:
{resume_section}

Question: {question}

Answer:
"""

# Projects template
projects_template = """
Based on the following projects, answer the question:

Projects:
{resume_section}

Question: {question}

Answer:
"""

# Availability template
availability_template = """
Based on the following availability information, answer the question:

Availability:
{resume_section}

Question: {question}

Answer:
"""

# Salary expectations template
salary_expectations_template = """
Based on the following salary expectations, answer the question:

Salary Expectations:
{resume_section}

Question: {question}

Answer:
"""

# Certifications template
certifications_template = """
Based on the following certifications, answer the question:

Certifications:
{resume_section}

Question: {question}

Answer:
"""

# Languages template
languages_template = """
Based on the following languages, answer the question:

Languages:
{resume_section}

Question: {question}

Answer:
"""

# Interests template
interests_template = """
Based on the following interests, answer the question:

Interests:
{resume_section}

Question: {question}

Answer:
"""

# Cover letter template
coverletter_template = """
Based on the following resume and job description, write a cover letter:

Resume:
{resume}

Job Description:
{job_description}

Company: {company}

Cover Letter:
"""

# Numeric question template
numeric_question_template = """
Based on the following resume information, provide a numeric answer to the question:

Education Details:
{resume_educations}

Experience Details:
{resume_jobs}

Projects:
{resume_projects}

Question: {question}

Provide only the number as the answer:
"""

# Options template
options_template = """
Based on the following resume and job application profile, answer the question by selecting the best option from the provided choices:

Resume:
{resume}

Job Application Profile:
{job_application_profile}

Question: {question}

Options:
{options}

Select the best option and provide only that option as the answer:
"""

# Resume or cover letter template
resume_or_cover_letter_template = """
Based on the following phrase, determine if it refers to a resume or cover letter:

Phrase: {phrase}

Answer with either "resume" or "cover letter":
"""

# Work preferences match template
is_work_preferences_match_template = """
Based on the following work preferences and job details, determine if the job matches the candidate's work preferences:

Work Preferences:
{work_preferences}

Job Details:
{job}

Return a JSON object with the following structure:
{{
    "match": true/false,
    "reason": "Brief explanation for the decision"
}}
"""

# Job relevance template
is_relavant_position_template = """
Based on the following resume and job description, determine if this position is relevant and suitable for the candidate. 
Provide a score from 1-10 and reasoning.

Resume:
{resume}

Job Description:
{job_description}

Work Preferences:
{work_preferences}

Please analyze and provide:
Score: [1-10]
Reasoning: [Detailed explanation]

Score: """

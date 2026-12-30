import requests 
from langchain_core.tools import tool 
import re 
from pydantic import BaseModel, Field 
from typing import Optional 

from config import JOB_API_URL, MAX_PAGES, MAX_RESULTS 

# Relevence Scoring Function 
def calculate_relevance(job, keywords):

    score = 0

    title = job["title"].lower()
    location = job["location"].lower()
    tags = " ".join(job.get("tags", [])).lower()
    description = job.get("description", "").lower()

    for word in keywords:

        pattern = r"\b" + re.escape(word) + r"\b"

        if re.search(pattern, title):
            score += 5

        if re.search(pattern, location):
            score += 3

        if re.search(pattern, tags):
            score += 2

        if re.search(pattern, description):
            score += 1

    return score

#Structured output from the user query object

class JobSearch(BaseModel):
    job_title: Optional[str] = Field(
        default = None, 
        description = "Job title requested by the user"
    )

    location: Optional[str] = Field(
        default= None ,
        description="Preferred city or country"
    )

    experience:Optional[int] = Field(
        default=None, 
        description="Years of experience specified by user"
    )

    remote: Optional[bool] = Field(
        default=None,
        description="Wheather the user wants remote work"
    )

    skills: list[str] = Field(
        default_factory=list,
        description="Technical skills mentioned by the user"
    )

# Checking keywords from query    
def matches_keywords(value, query):

    keywords = query.lower().split()

    return all(
        re.search(
            r"\b" + re.escape(word) + r"\b",
            value.lower()
        )
        for word in keywords
    )
# To filter the job 
def filter_job(job, search_parameters):

    # Job title filter
    if search_parameters.job_title:
        if not matches_keywords(
            job["title"],
            search_parameters.job_title
        ):
            return False

    # Location filter
    if search_parameters.location:
        if not matches_keywords(
            job["location"],
            search_parameters.location
        ):
            return False

    # Remote filter
    if search_parameters.remote is not None:
        if job.get("remote") != search_parameters.remote:
            return False

    # Skills filter
    if search_parameters.skills:

        search_text = (
            job.get("description", "") + " " +
            " ".join(job.get("tags", []))
        )

        for skill in search_parameters.skills:
            if not matches_keywords(search_text, skill):
                return False

    return True

# Searching Jobs from API call
def search_jobs(search_parameters: JobSearch):
    url = JOB_API_URL
    result = []
    page = 0
    max_pages = MAX_PAGES

    keywords = (
        (search_parameters.job_title or "") + " " +
        (search_parameters.location or "") + " " +
        " ".join(search_parameters.skills)
    ).lower().split()

    keywords = list(set(keywords))

    while url and page < max_pages:

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()
        jobs = data["data"]

        page += 1

        print(f"Searching page {page}: {len(jobs)} jobs")

        for job in jobs:

            if filter_job(job, search_parameters):

                score = calculate_relevance(job, keywords)

                result.append({
                    "title": job["title"],
                    "company": job["company_name"],
                    "location": job["location"],
                    "remote": job.get("remote"),
                    "url": job["url"],
                    "score": score
                })

        # Retain your existing early stopping
        if len(result) >= MAX_RESULTS:
            break

        url = data["links"].get("next")

    result.sort(
        key=lambda job: job["score"],
        reverse=True
    )

    return result[:MAX_RESULTS]

# This tool helps to call JobSearch object and get the structured searched result
@tool(args_schema=JobSearch)
def find_jobs(
    job_title: str | None = None,
    location: str | None = None,
    experience: int | None = None,
    remote: bool | None = None,
    skills: list[str] | None = None
) -> list[dict]:
    """
    Search for relevant job opportunities based on
    job title, location, remote preference and skills.
    """

    search_parameters = JobSearch(
        job_title=job_title,
        location=location,
        experience=experience,
        remote=remote,
        skills=skills or []
    )

    results = search_jobs(search_parameters)

    return results



if __name__ == "__main__":
    results = find_jobs.invoke({
        "job_title": "AI Engineer",
        "location" : "Berlin",
        "remote": True
    })

    print(results)    
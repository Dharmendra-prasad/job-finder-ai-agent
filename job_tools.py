
import requests
import re
import time
import math
import streamlit as st

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from threading import Lock

from config import JOB_API_URL, MAX_PAGES, MAX_RESULTS


# ==================================================
# RELEVANCE SCORING
# ==================================================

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


# ==================================================
# STRUCTURED SEARCH PARAMETERS
# ==================================================

class JobSearch(BaseModel):

    job_title: Optional[str] = Field(
        default=None,
        description="Job title requested by the user"
    )

    location: Optional[str] = Field(
        default=None,
        description="Preferred city or country"
    )

    experience: Optional[int] = Field(
        default=None,
        description="Years of experience specified by user"
    )

    remote: Optional[bool] = Field(
        default=None,
        description="Whether the user wants remote work"
    )

    skills: list[str] = Field(
        default_factory=list,
        description="Technical skills mentioned by the user"
    )


# ==================================================
# KEYWORD MATCHING
# ==================================================

def matches_keywords(value, query):

    keywords = query.lower().split()

    return all(
        re.search(
            r"\b" + re.escape(word) + r"\b",
            value.lower()
        )
        for word in keywords
    )


# ==================================================
# JOB FILTERING
# ==================================================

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


# ==================================================
# CUSTOM API EXCEPTION
# ==================================================

class JobAPIError(Exception):
    pass


# ==================================================
# SHARED RATE LIMIT STATE
# ==================================================

@st.cache_resource
def get_rate_limit_state():

    return {
        "blocked_until": 0.0,
        "lock": Lock()
    }


# ==================================================
# RETRY-AFTER HEADER HANDLING
# ==================================================

def get_retry_delay(response):

    retry_after = response.headers.get("Retry-After")

    if retry_after:

        # Retry-After provided in seconds
        try:
            return max(1, int(retry_after))

        except ValueError:

            # Retry-After provided as an HTTP date
            try:
                retry_date = parsedate_to_datetime(
                    retry_after
                )

                if retry_date.tzinfo is None:
                    retry_date = retry_date.replace(
                        tzinfo=timezone.utc
                    )

                delay = (
                    retry_date -
                    datetime.now(timezone.utc)
                ).total_seconds()

                return max(1, math.ceil(delay))

            except (ValueError, TypeError, OverflowError):
                pass

    # Default cooldown: 5 minutes
    return 300


# ==================================================
# CACHED API REQUEST WITH RATE LIMIT HANDLING
# ==================================================

@st.cache_data(
    ttl=900,
    show_spinner=False,
    max_entries=20
)
def fetch_job_page(url: str):

    state = get_rate_limit_state()

    with state["lock"]:

        remaining = (
            state["blocked_until"] - time.monotonic()
        )

        # Prevent requests during an active cooldown
        if remaining > 0:

            raise JobAPIError(
                "The job search service is temporarily "
                "rate-limited. Please try again in "
                f"{math.ceil(remaining)} seconds."
            )

        try:

            response = requests.get(
                url,
                timeout=30
            )

            # Handle API rate limiting
            if response.status_code == 429:

                retry_delay = get_retry_delay(response)

                state["blocked_until"] = (
                    time.monotonic() + retry_delay
                )

                print(
                    f"[Job API] HTTP 429 received. "
                    f"Cooldown activated for "
                    f"{retry_delay} seconds."
                )

                raise JobAPIError(
                    "The job search service is temporarily "
                    "rate-limited. Please try again in "
                    f"{retry_delay} seconds."
                )

            response.raise_for_status()

            data = response.json()

            print("[Job API] Successfully fetched API page.")

            return data

        except requests.exceptions.Timeout:

            raise JobAPIError(
                "The job search service took too long "
                "to respond. Please try again later."
            )

        except requests.exceptions.ConnectionError:

            raise JobAPIError(
                "Unable to connect to the job search "
                "service. Please try again later."
            )

        except requests.exceptions.HTTPError as error:

            raise JobAPIError(
                "Job search service returned HTTP "
                f"{error.response.status_code}."
            )

        except requests.exceptions.RequestException:

            raise JobAPIError(
                "An unexpected job search service "
                "error occurred."
            )


# ==================================================
# JOB SEARCH AND PAGINATION
# ==================================================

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

        data = fetch_job_page(url)

        jobs = data["data"]

        page += 1

        print(
            f"Searching page {page}: {len(jobs)} jobs"
        )

        for job in jobs:

            if filter_job(job, search_parameters):

                score = calculate_relevance(
                    job,
                    keywords
                )

                result.append({
                    "title": job["title"],
                    "company": job["company_name"],
                    "location": job["location"],
                    "remote": job.get("remote"),
                    "url": job["url"],
                    "score": score
                })

        # Early stopping
        if len(result) >= MAX_RESULTS:
            break

        url = data["links"].get("next")

    result.sort(
        key=lambda job: job["score"],
        reverse=True
    )

    return result[:MAX_RESULTS]


# ==================================================
# LANGCHAIN JOB SEARCH TOOL
# ==================================================

@tool(args_schema=JobSearch)
def find_jobs(
    job_title: str | None = None,
    location: str | None = None,
    experience: int | None = None,
    remote: bool | None = None,
    skills: list[str] | None = None
) -> list[dict] | dict:

    """
    Search for relevant job opportunities based on
    job title, location, remote preference and skills.

    If the job search service is unavailable or
    rate-limited, inform the user using the returned
    error message. Do not invent job listings or
    immediately retry a rate-limited request.
    """

    search_parameters = JobSearch(
        job_title=job_title,
        location=location,
        experience=experience,
        remote=remote,
        skills=skills or []
    )

    try:

        results = search_jobs(search_parameters)

        return results

    except JobAPIError as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==================================================
# LOCAL TOOL TESTING
# ==================================================

if __name__ == "__main__":

    results = find_jobs.invoke({
        "job_title": "AI Engineer",
        "location": "Berlin",
        "remote": True
    })

    print(results)

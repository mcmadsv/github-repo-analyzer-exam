import os
from datetime import UTC, datetime

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://127.0.0.1:5000")


def get_repository(owner, repo):
    owner = owner.strip()
    repo = repo.strip()

    if not owner or not repo:
        st.error("Please enter both owner and repository name")
        return None

    try:
        response = httpx.get(
            f"{API_URL}/repositories/{owner}/{repo}",
            timeout=25,
        )
        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as error:
        try:
            message = error.response.json().get("error", "Unknown error")
        except ValueError:
            message = "API returned an error"

        st.error(message)

    except httpx.ConnectError:
        st.error("Could not connect to the API")

    except httpx.TimeoutException:
        st.error("The API took too long to respond")

    except httpx.RequestError, ValueError:
        st.error("An error occurred while contacting the API")

    return None


def days_since_push(data):
    if not data["pushed_at"]:
        return "Unknown"

    pushed_at = datetime.fromisoformat(data["pushed_at"])
    return (datetime.now(UTC) - pushed_at).days


def show_repository(data):
    st.header(data["name"])
    st.write(data["description"] or "No description available")
    st.write(data["url"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Stars", data["stars"])
    col2.metric("Forks", data["forks"])
    col3.metric("Open issues and PRs", data["open_issues_and_prs"])

    st.write("Created:", data["created_at"][:10])
    st.write("Last push:", (data["pushed_at"] or "Unknown")[:10])
    st.write("Days since last push:", days_since_push(data))

    if data["archived"]:
        st.warning("This repository is archived")
    else:
        st.write("Archived: No")

    st.subheader("Programming languages")

    if data["languages"]:
        languages = []

        for language, percentage in data["languages"].items():
            languages.append(
                {
                    "Language": language,
                    "Percentage": percentage,
                }
            )

        st.bar_chart(languages, x="Language", y="Percentage")
        st.dataframe(languages)
    else:
        st.info("No language data available")


def compare_repositories(first, second):
    st.header("Repository comparison")

    comparison = [
        {
            "Metric": "Repository",
            "Repository 1": first["name"],
            "Repository 2": second["name"],
        },
        {
            "Metric": "Stars",
            "Repository 1": str(first["stars"]),
            "Repository 2": str(second["stars"]),
        },
        {
            "Metric": "Forks",
            "Repository 1": str(first["forks"]),
            "Repository 2": str(second["forks"]),
        },
        {
            "Metric": "Open issues and PRs",
            "Repository 1": str(first["open_issues_and_prs"]),
            "Repository 2": str(second["open_issues_and_prs"]),
        },
        {
            "Metric": "Days since last push",
            "Repository 1": str(days_since_push(first)),
            "Repository 2": str(days_since_push(second)),
        },
        {
            "Metric": "Archived",
            "Repository 1": "Yes" if first["archived"] else "No",
            "Repository 2": "Yes" if second["archived"] else "No",
        },
    ]

    st.table(comparison)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        show_repository(first)

    with col2:
        show_repository(second)


st.set_page_config(page_title="GitHub Repository Analyzer", layout="wide")
st.title("GitHub Repository Analyzer")

mode = st.radio(
    "Choose mode",
    ["Analyze repository", "Compare repositories"],
)

if mode == "Analyze repository":
    with st.form("repository_search"):
        owner = st.text_input("GitHub owner")
        repo = st.text_input("Repository name")

        submitted = st.form_submit_button("Analyze repository")

    if submitted:
        data = get_repository(owner, repo)

        if data is not None:
            show_repository(data)

else:
    with st.form("repository_comparison"):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Repository 1")
            owner1 = st.text_input("GitHub owner", key="owner1")
            repo1 = st.text_input("Repository name", key="repo1")

        with col2:
            st.subheader("Repository 2")
            owner2 = st.text_input("GitHub owner", key="owner2")
            repo2 = st.text_input("Repository name", key="repo2")

        submitted = st.form_submit_button("Compare repositories")

    if submitted:
        first = get_repository(owner1, repo1)
        second = get_repository(owner2, repo2)

        if first is not None and second is not None:
            compare_repositories(first, second)

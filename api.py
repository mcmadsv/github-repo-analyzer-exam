import httpx
from flask import Flask

app = Flask(__name__)

GITHUB_API = "https://api.github.com/repos"


def analyze_repository(owner, repo):
    url = f"{GITHUB_API}/{owner}/{repo}"

    response = httpx.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    response = httpx.get(f"{url}/languages", timeout=10)
    response.raise_for_status()
    languages = response.json()

    total = sum(languages.values())
    percentages = {}

    for language, size in languages.items():
        percentages[language] = round(size / total * 100, 2)

    return {
        "name": data["full_name"],
        "description": data["description"],
        "url": data["html_url"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues_and_prs": data["open_issues_count"],
        "created_at": data["created_at"],
        "pushed_at": data["pushed_at"],
        "languages": percentages,
        "archived": data["archived"],
    }


@app.get("/repositories/<owner>/<repo>")
def get_repository(owner, repo):
    owner = owner.strip()
    repo = repo.strip()

    if not owner or not repo:
        return {"error": "Owner and repository are required"}, 400

    if not owner.replace("-", "").isalnum():
        return {"error": "Invalid owner"}, 400

    if not repo.replace("-", "").replace("_", "").replace(".", "").isalnum():
        return {"error": "Invalid repository name"}, 400

    try:
        return analyze_repository(owner, repo)

    except httpx.HTTPStatusError as error:
        if error.response.status_code == 404:
            return {"error": "Repository not found"}, 404

        if error.response.status_code in (403, 429):
            return {"error": "GitHub API access or rate limit exceeded"}, 503

        return {"error": "GitHub API error"}, 502

    except httpx.RequestError:
        return {"error": "Could not connect to GitHub"}, 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

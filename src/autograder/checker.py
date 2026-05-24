import urllib.request
import json

def check_repo(url):
    username, repo = url.rstrip('/').split('/')[-2:]
    api_url = f"https://api.github.com/repos/{username}/{repo}"
    
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "autograder"})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read())
    except Exception:
        return {"is_git_repo": False, "main_exists": False, "feature_exists": False, "file1_exists": False}

    branches_url = f"{api_url}/branches"
    req = urllib.request.Request(branches_url, headers={"User-Agent": "autograder"})
    with urllib.request.urlopen(req) as response:
        branches = json.loads(response.read())
    branch_names = [b["name"] for b in branches]

    file_url = f"{api_url}/contents/file1.txt?ref=main"
    try:
        req = urllib.request.Request(file_url, headers={"User-Agent": "autograder"})
        urllib.request.urlopen(req)
        file1_exists = True
    except Exception:
        file1_exists = False

    return {
        "is_git_repo": True,
        "main_exists": "main" in branch_names,
        "feature_exists": "feature" in branch_names,
        "file1_exists": file1_exists
    }

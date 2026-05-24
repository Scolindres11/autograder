import urllib.request
import json
import sys

def check_repo(url):
    url = url.rstrip('/')
    parts = url.replace('https://github.com/', '').split('/')
    username = parts[0]
    repo = parts[1]
    api_url = f"https://api.github.com/repos/{username}/{repo}"

    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "autograde"})
        with urllib.request.urlopen(req) as response:
            json.loads(response.read())
    except Exception:
        return {"is_git_repo": False, "main_exists": False, "feature_exists": False, "file1_exists": False}

    branches_url = f"{api_url}/branches"
    req = urllib.request.Request(branches_url, headers={"User-Agent": "autograde"})
    with urllib.request.urlopen(req) as response:
        branches = json.loads(response.read())
    branch_names = [b["name"] for b in branches]

    file_url = f"{api_url}/contents/file1.txt?ref=main"
    try:
        req = urllib.request.Request(file_url, headers={"User-Agent": "autograde"})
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

def main():
    if len(sys.argv) != 2:
        print("Usage: autograde <github_url>")
        sys.exit(1)
    url = sys.argv[1]
    result = check_repo(url)
    print(f"Is git repo: {'PASS' if result['is_git_repo'] else 'FAIL'}")
    print(f"Main exists: {'PASS' if result['main_exists'] else 'FAIL'}")
    print(f"Feature exists: {'PASS' if result['feature_exists'] else 'FAIL'}")
    print(f"File1 exists: {'PASS' if result['file1_exists'] else 'FAIL'}")

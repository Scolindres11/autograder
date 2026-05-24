from autograder.checker import check_repo

def test_valid_repo():
    result = check_repo("https://github.com/Scolindres11/my-project")
    assert result["is_git_repo"] == True

def test_main_exists():
    result = check_repo("https://github.com/Scolindres11/my-project")
    assert result["main_exists"] == True

def test_feature_exists():
    result = check_repo("https://github.com/Scolindres11/my-project")
    assert result["feature_exists"] == True

def test_file1_exists():
    result = check_repo("https://github.com/Scolindres11/my-project")
    assert result["file1_exists"] == True

import pytest

from backend.app.services.repository import validate_github_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://github.com/user/project",
            "https://github.com/user/project.git",
        ),
        (
            "https://github.com/user/project.git",
            "https://github.com/user/project.git",
        ),
        (
            "https://github.com/user/project/",
            "https://github.com/user/project.git",
        ),
    ],
)
def test_valid_repository(url, expected):
    assert validate_github_url(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "",
        "http://github.com/user/project",
        "https://gitlab.com/user/project",
        "https://github.com",
        "https://github.com/user",
        "https://github.com/user/project/issues",
        "https://github.com/user/project?test=1",
        "https://github.com/user/project#main",
        "https://github.com.evil.com/user/project",
        "https://github.com/user/..",
        "file:///etc/passwd",
        "https://github.com/../project",
    ],
)
def test_invalid_repository(url):
    with pytest.raises(ValueError):
        validate_github_url(url)
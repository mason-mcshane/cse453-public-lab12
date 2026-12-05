
# Bell-LaPadula model and policy tests
# Author: Lucas De Almeida

from control import (
    SecurityLevel,
    can_read,
    can_write,
    get_user_level,
    get_security_level
)

levels = [
    SecurityLevel.PUBLIC,
    SecurityLevel.CONFIDENTIAL,
    SecurityLevel.PRIVILEGED,
    SecurityLevel.SECRET
]

read_matrix = [
    [True,  False, False, False],
    [True,  True,  False, False],
    [True,  True,  True,  False],
    [True,  True,  True,  True]
]

write_matrix = [
    [True,  True,  True,  True],
    [False, True,  True,  True],
    [False, False, True,  True],
    [False, False, False, True]
]

passed = 0
failed = 0


def check(description, expected, actual):
    global passed, failed

    if actual == expected:
        passed += 1
        status = "PASS"
    else:
        failed += 1
        status = "FAIL"

    print(f"[{status}] {description}")
    print(f"       Expected: {expected}, Actual: {actual}")


def test_model():
    print("\n=== SIMPLE SECURITY PROPERTY ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):
            check(
                f"{subject.name} reads {asset.name}",
                read_matrix[i][j],
                can_read(subject, asset)
            )

    print("\n=== STAR PROPERTY ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):
            check(
                f"{subject.name} writes {asset.name}",
                write_matrix[i][j],
                can_write(subject, asset)
            )


def test_policy():
    print("\n=== USER SECURITY POLICY ===")

    users = {
        "AdmiralAbe": SecurityLevel.SECRET,
        "CaptainCharlie": SecurityLevel.PRIVILEGED,
        "SeamanSam": SecurityLevel.CONFIDENTIAL,
        "SeamanSue": SecurityLevel.CONFIDENTIAL,
        "SeamanSly": SecurityLevel.CONFIDENTIAL,
        "UnknownUser": SecurityLevel.PUBLIC
    }

    for username, expected in users.items():
        check(
            f"Clearance for {username}",
            expected.name,
            get_user_level(username).name
        )

    print("\n=== RESOURCE SECURITY LEVELS ===")

    for level in levels:
        check(
            f"Parse classification {level.name}",
            level.name,
            get_security_level(level.name.title()).name
        )


if __name__ == "__main__":
    test_model()
    test_policy()

    print("\n" + "=" * 45)
    print("TEST SUMMARY")
    print(f"Total:  {passed + failed}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("=" * 45)

    raise SystemExit(1 if failed else 0)

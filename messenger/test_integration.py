
# Bell-LaPadula integration tests
# Author: Lucas De Almeida

from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO

from control import SecurityLevel
from message import Message
from messages import Messages
from interact import Interact


FILE_NAME = Path(__file__).resolve().parent / "messages.txt"

levels = [
    SecurityLevel.PUBLIC,
    SecurityLevel.CONFIDENTIAL,
    SecurityLevel.PRIVILEGED,
    SecurityLevel.SECRET
]

# Representative message ID for each classification
message_ids = [101, 100, 107, 106]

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


# ------------------------------
# Testing utilities
# ------------------------------

def fresh_messages():
    """Reset the message collection before each test."""
    Message._id_next = 100
    return Messages(FILE_NAME)


def capture(function, *args):
    """Capture printed output and the return value."""
    output = StringIO()

    with redirect_stdout(output):
        result = function(*args)

    return result, output.getvalue()


def check(description, success, details=""):
    global passed, failed

    if success:
        passed += 1
        status = "PASS"
    else:
        failed += 1
        status = "FAIL"

    print(f"[{status}] {description}")

    if details and not success:
        print(f"       {details}")


# ------------------------------
# Display tests
# ------------------------------

def test_display():
    print("\n=== DISPLAY: NO READ UP ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):

            messages = fresh_messages()
            id_ = message_ids[j]

            _, output = capture(
                messages.display, subject
            )

            expected = read_matrix[i][j]
            actual = f"[{id_}]" in output

            check(
                f"{subject.name} lists {asset.name}",
                actual == expected,
                f"Expected visibility: {expected}, "
                f"Actual: {actual}"
            )


# ------------------------------
# Show tests
# ------------------------------

def test_show():
    print("\n=== SHOW: NO READ UP ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):

            messages = fresh_messages()
            id_ = message_ids[j]

            original = messages._find(id_)._text

            result, output = capture(
                messages.show, id_, subject
            )

            expected = read_matrix[i][j]
            visible = original in output

            check(
                f"{subject.name} reads {asset.name}",
                result == expected
                and visible == expected,
                f"Expected: {expected}, "
                f"Returned: {result}, "
                f"Content visible: {visible}"
            )


# ------------------------------
# Add tests
# ------------------------------

def test_add():
    print("\n=== ADD: NO WRITE DOWN ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):

            messages = fresh_messages()
            before = len(messages._messages)

            result, output = capture(
                messages.add,
                "INTEGRATION_TEST_MESSAGE",
                "TestAuthor",
                "1 January 1945",
                asset,
                subject
            )

            after = len(messages._messages)
            expected = write_matrix[i][j]

            correct_state = (
                after == before + 1
                if expected
                else after == before
            )

            if expected and correct_state:
                created = messages._messages[-1]

                correct_state = (
                    created.get_level() == asset
                    and created._text
                    == "INTEGRATION_TEST_MESSAGE"
                )

            check(
                f"{subject.name} creates {asset.name}",
                result == expected and correct_state,
                f"Expected: {expected}, "
                f"Returned: {result}, "
                f"Count before: {before}, "
                f"Count after: {after}"
            )


# ------------------------------
# Update tests
# ------------------------------

def test_update():
    print("\n=== UPDATE: NO WRITE DOWN ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):

            messages = fresh_messages()
            id_ = message_ids[j]

            target = messages._find(id_)
            original = target._text
            original_level = target.get_level()

            result, output = capture(
                messages.update,
                id_,
                "UPDATED_TEST_MESSAGE",
                subject
            )

            expected = write_matrix[i][j]

            expected_text = (
                "UPDATED_TEST_MESSAGE"
                if expected
                else original
            )

            correct_state = (
                target._text == expected_text
                and target.get_level() == original_level
            )

            # Updating must not disclose the original text
            no_leakage = original not in output

            check(
                f"{subject.name} updates {asset.name}",
                result == expected
                and correct_state
                and no_leakage,
                f"Expected: {expected}, "
                f"Returned: {result}, "
                f"Correct state: {correct_state}, "
                f"No leakage: {no_leakage}"
            )


# ------------------------------
# Remove tests
# ------------------------------

def test_remove():
    print("\n=== REMOVE: NO WRITE DOWN ===")

    for i, subject in enumerate(levels):
        for j, asset in enumerate(levels):

            messages = fresh_messages()
            id_ = message_ids[j]

            target = messages._find(id_)
            original = target._text

            result, output = capture(
                messages.remove, id_, subject
            )

            expected = write_matrix[i][j]
            removed = messages._find(id_) is None

            correct_state = removed == expected

            if not expected:
                correct_state = (
                    correct_state
                    and target._text == original
                    and not target.is_empty()
                )

            check(
                f"{subject.name} removes {asset.name}",
                result == expected
                and correct_state
                and original not in output,
                f"Expected: {expected}, "
                f"Returned: {result}, "
                f"Removed: {removed}"
            )


# ------------------------------
# Authentication tests
# ------------------------------

def test_authentication():
    print("\n=== AUTHENTICATION AND CLEARANCE ===")

    users = {
        "AdmiralAbe": SecurityLevel.SECRET,
        "CaptainCharlie": SecurityLevel.PRIVILEGED,
        "SeamanSam": SecurityLevel.CONFIDENTIAL,
        "SeamanSue": SecurityLevel.CONFIDENTIAL,
        "SeamanSly": SecurityLevel.CONFIDENTIAL,
        "UnknownUser": SecurityLevel.PUBLIC
    }

    for username, expected in users.items():
        messages = fresh_messages()

        try:
            user = Interact(
                username, "password", messages
            )

            check(
                f"Login and clearance: {username}",
                user._level == expected
            )

        except PermissionError:
            check(
                f"Login and clearance: {username}",
                False
            )

    for username in ["AdmiralAbe", "UnknownUser"]:

        try:
            Interact(
                username,
                "wrong_password",
                fresh_messages()
            )

            rejected = False

        except PermissionError:
            rejected = True

        check(
            f"Reject invalid password: {username}",
            rejected
        )


# ------------------------------
# Edge cases
# ------------------------------

def test_edge_cases():
    print("\n=== EDGE CASES ===")

    subject = SecurityLevel.SECRET

    messages = fresh_messages()
    result, output = capture(
        messages.show, 9999, subject
    )

    check("Read nonexistent message", result is False)

    messages = fresh_messages()
    result, output = capture(
        messages.update, 9999, "TEST", subject
    )

    check("Update nonexistent message", result is False)

    messages = fresh_messages()
    result, output = capture(
        messages.remove, 9999, subject
    )

    check("Remove nonexistent message", result is False)

    # Write up without read up
    messages = fresh_messages()
    original = messages._find(106)._text

    result, output = capture(
        messages.update,
        106,
        "WRITE_UP_TEST",
        SecurityLevel.CONFIDENTIAL
    )

    read_result, read_output = capture(
        messages.show,
        106,
        SecurityLevel.CONFIDENTIAL
    )

    check(
        "Write up without unauthorized disclosure",
        result is True
        and original not in output
        and read_result is False
        and "WRITE_UP_TEST" not in read_output
    )

    check(
        "Classification preserved after update",
        messages._find(106).get_level()
        == SecurityLevel.SECRET
    )


# ------------------------------
# Main test runner
# ------------------------------

if __name__ == "__main__":

    test_display()
    test_show()
    test_add()
    test_update()
    test_remove()
    test_authentication()
    test_edge_cases()

    print("\n" + "=" * 45)
    print("INTEGRATION TEST SUMMARY")
    print(f"Total:  {passed + failed}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("=" * 45)

    raise SystemExit(1 if failed else 0)

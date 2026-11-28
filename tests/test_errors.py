from harness_py.errors import normalize_error
from harness_py.runtime import ConfirmationRequired


def test_normalize_error_categories():
    assert normalize_error(TimeoutError("slow")).category == "timeout"
    assert normalize_error(ValueError("invalid JSON")).category == "malformed-response"
    confirmation = normalize_error(ConfirmationRequired("approve"))
    assert confirmation.category == "confirmation-required"
    assert confirmation.user_action == "approve or revise command"

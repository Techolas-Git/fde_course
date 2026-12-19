from tests.hmac_cases import run_cases
from exercises.ex10_verify_hmac import verify


def test_ex10_verify():
    run_cases(verify)

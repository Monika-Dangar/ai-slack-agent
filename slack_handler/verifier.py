# slack_handler/verifier.py

import hmac
import hashlib
import os

def verify_slack_request(raw_body: bytes, timestamp: str, signature: str):
    """
    Verifies the authenticity of a Slack request.
    """
    signing_secret = os.environ["SLACK_SIGNING_SECRET"]
    print("Verifying Slack request signature.")

    basestring = f"v0:{timestamp}:{raw_body.decode()}".encode("utf-8")
    computed = (
        "v0="
        + hmac.new(
            signing_secret.encode("utf-8"),
            basestring,
            hashlib.sha256
        ).hexdigest()
    )

    print(f"Computed signature: {computed}")
    print(f"Incoming signature: {signature}")

    if not hmac.compare_digest(computed, signature):
        print("Invalid Slack signature.")
        raise Exception("Invalid Slack signature.")
    
    print("Slack signature verified successfully.")

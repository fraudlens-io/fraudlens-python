# fraudlens (Python)

Thin **server** client for the [FraudLens](https://fraudlens.io) antifraud API (`fk_sk_*` only).

```bash
pip install -e .
```

```python
from fraudlens import FraudLens

fl = FraudLens(secret_key="fk_sk_…")
res = fl.assess(
    email="user@example.com",
    session_id="ses_…",
    user_id="merchant-user-1",
    context={"flow": "signup"},
)
# res["score"] — higher = higher fraud risk
# res["action"] — allow | challenge | block (you enforce)
```

Hang browser collect first: [examples/hang](https://github.com/fraudlens-io/fraudlens-examples/tree/main/hang).  
Full kit (OpenAPI, Postman, curl, Express): [fraudlens-examples](https://github.com/fraudlens-io/fraudlens-examples).

EmailRep migration: https://fraudlens.io/blog/migrate-from-emailrep.html

MIT · Proprietary scoring stays in FraudLens Cloud.

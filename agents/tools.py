from __future__ import annotations

import random
import time


def search_docs(
    query: str,
    *,
    simulate_slow: bool = False,
    fail_rate: float = 0.0,
    rng: random.Random | None = None,
) -> str:
    source = rng if rng is not None else random

    if simulate_slow:
        time.sleep(source.uniform(2.0, 3.0))

    if source.random() < fail_rate:
        raise RuntimeError("TOOL_EXECUTION_ERROR")

    return f"Knowledge result for: {query}"

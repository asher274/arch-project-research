from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

from .models import CanonicalReport, Snapshot


def assemble_report(
    packet: dict[str, Any],
    *,
    generated_at: datetime | None = None,
    previous_snapshot_id: str | None = None,
) -> CanonicalReport:
    """Build the canonical report model from an agent-produced research packet."""
    timestamp = generated_at or datetime.now(UTC)
    payload = dict(packet)
    stable_input = json.dumps(packet, sort_keys=True, default=str, separators=(",", ":"))
    snapshot_id = (
        f"apr-{timestamp:%Y%m%dT%H%M%SZ}-{hashlib.sha256(stable_input.encode()).hexdigest()[:10]}"
    )
    payload["snapshot"] = Snapshot(
        id=snapshot_id,
        generated_at=timestamp,
        immutable=True,
        previous_snapshot_id=previous_snapshot_id,
    )
    return CanonicalReport.model_validate(payload)

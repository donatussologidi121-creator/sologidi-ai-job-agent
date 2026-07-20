from __future__ import annotations

from app.models import Application

APPLICATION_STATUSES = {
    "draft",
    "ready_for_review",
    "approved",
    "submitted",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
}

ALLOWED_TRANSITIONS = {
    "draft": {"ready_for_review", "withdrawn"},
    "ready_for_review": {"draft", "approved", "rejected", "withdrawn"},
    "approved": {"ready_for_review", "submitted", "withdrawn"},
    "submitted": {"interview", "offer", "rejected", "withdrawn"},
    "interview": {"offer", "rejected", "withdrawn"},
    "offer": {"withdrawn"},
    "rejected": set(),
    "withdrawn": set(),
}


def transition_application(application: Application, target: str) -> Application:
    if target not in APPLICATION_STATUSES:
        raise ValueError(f"Unsupported application status: {target}")
    if target == application.status:
        return application
    if target not in ALLOWED_TRANSITIONS.get(application.status, set()):
        raise ValueError(
            f"Cannot move application from {application.status} to {target}"
        )
    application.status = target
    application.approved = target in {"approved", "submitted", "interview", "offer"}
    return application

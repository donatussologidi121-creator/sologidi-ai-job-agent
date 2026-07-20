import pytest
from app.models import Application
from app.services.workflow import transition_application


def test_application_happy_path_and_manual_submission():
    application = Application(status="draft", approved=False)
    for target in ("ready_for_review", "approved", "submitted", "interview", "offer"):
        transition_application(application, target)
    assert application.status == "offer"


def test_application_cannot_skip_human_approval():
    application = Application(status="ready_for_review", approved=False)
    with pytest.raises(ValueError):
        transition_application(application, "submitted")

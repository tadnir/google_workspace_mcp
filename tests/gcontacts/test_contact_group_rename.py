"""manage_contact_group(action="update") sends the group's current etag."""

from typing import Any, Callable
from unittest.mock import MagicMock

import pytest

from gcontacts.contacts_tools import manage_contact_group


def _unwrap(function: Callable[..., Any]) -> Callable[..., Any]:
    """Get the tool implementation without authentication/error decorators."""
    while hasattr(function, "__wrapped__"):
        function = function.__wrapped__
    return function


@pytest.mark.asyncio
async def test_rename_sends_the_current_etag() -> None:
    service = MagicMock()
    groups = service.contactGroups.return_value
    groups.get.return_value.execute.return_value = {
        "resourceName": "contactGroups/g1",
        "etag": "etag-1",
        "name": "Old",
    }
    groups.update.return_value.execute.return_value = {"name": "New"}

    result = await _unwrap(manage_contact_group)(
        service=service,
        user_google_email="user@example.com",
        action="update",
        group_id="g1",
        name="New",
    )

    groups.get.assert_called_once_with(resourceName="contactGroups/g1")
    groups.update.assert_called_once_with(
        resourceName="contactGroups/g1",
        body={"contactGroup": {"name": "New", "etag": "etag-1"}},
    )
    assert "Name: New" in result

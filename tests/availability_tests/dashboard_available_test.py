import pytest

def test_dashboard_accessible_for_user(client_user):
    response = client_user.get('/dashboard')
    print()
    assert 200 <= response.status_code < 300
import pytest

def admin_page_availablity_test(client_admin):
    responce = client_admin.get('/admin')
    assert 200 <= responce.status_code < 300
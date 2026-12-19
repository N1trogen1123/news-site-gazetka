import pytest

def test_available_moder_page(client_moder):
    responce = client_moder.get('/moderation')
    assert 200 <= responce.status_code < 300
    
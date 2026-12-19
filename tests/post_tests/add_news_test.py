from data.news import News
from data import db_session
import pytest
from sqlalchemy import select
from flask_login import current_user

def add_news(client_user):
    responce = client_user.post('/add_news', data={'title': 'testnews', 'category_id': 1, 'content': 'testnewsyouknowrthatitisjusttest', 'image': None})
    assert responce.status_code >= 300 or responce.status_code >= 200

    test_news = db_session.scalars(select(News).where(News.title =='testnews')).first()

    assert test_news is not None
    assert test_news.content == 'testnewsyouknowrthatitisjusttest'
    assert test_news.category_id == 1
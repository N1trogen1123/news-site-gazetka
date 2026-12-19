import os
import pytest
from app import create_app
from data import db_session
from data.db_session import SqlAlchemyBase
import datetime as dt
from data.users import UserLevel

from data.users import User

from werkzeug.security import generate_password_hash

@pytest.fixture(scope='session')
def app():

    app = create_app()
    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-key-nahui-pohui",
        "UPLOAD_FOLDER": "static/uploads/test_news",
        "SQLALCHEMY_DATABASE_URI": 'sqlite:///:memory:'
    })

    # Инициализируем базу данных (внутри global_init должна быть логика создания таблиц)
    db_session.global_init(db_url=app.config["SQLALCHEMY_DATABASE_URI"]) 

    yield app

    # Очистка после всех тестов
    if os.path.exists(app.config['UPLOAD_FOLDER']):
        import shutil
        shutil.rmtree(app.config['UPLOAD_FOLDER'])

@pytest.fixture(scope='session')
def db_sess():
    session = db_session.create_session()
    yield session
    session.close()

@pytest.fixture(scope='function')
def client(app):
    return app.test_client()

@pytest.fixture(scope='function')
def authenticated_client(client, db_sess, clean_database):
    def _create(user_role: UserLevel = UserLevel.USER):

        user = User()

        user.username = f'testguy_{user_role.lower()}'
        user.email = f'{user.username}@mail.ru'
        user.hashed_password = generate_password_hash('12345')
        user.level = user_role
        user.is_banned = 0
        user.created_at = dt.datetime.now(dt.timezone.utc)

        db_sess.add(user)
        db_sess.commit()

        client.post('/auth/login', data={'email': user.email, 'password': '12345'}, follow_redirects=True)
        return client
    yield _create
    clean_database()


@pytest.fixture(scope='function')
def client_admin(authenticated_client):
    return authenticated_client(UserLevel.ADMIN)


@pytest.fixture(scope='function')
def client_moder(authenticated_client):
    return authenticated_client(UserLevel.MODERATOR)


@pytest.fixture(scope='function')
def client_user(authenticated_client):
    return authenticated_client(UserLevel.USER)


@pytest.fixture(scope='function', autouse=True)
def clean_database(app):
    """Автоматически очищает все таблицы перед каждым тестом."""
    with app.app_context():
        session = db_session.create_session()
        try:
            engine = session.get_bind()
            
            SqlAlchemyBase.metadata.drop_all(engine)
            SqlAlchemyBase.metadata.create_all(engine)
            
        finally:
            session.close()
            db_session.db_session.remove() 
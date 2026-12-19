from flaskr.db import get_db

def create_user_and_post(app, username, title, body="Текст"):
    with app.app_context():
        db = get_db()
        cur = db.execute("INSERT INTO user (username, password) VALUES (?, ?)", (username, "pbkdf2:sha256:test"))
        uid = cur.lastrowid
        db.execute("INSERT INTO post (author_id, title, body) VALUES (?, ?, ?)", (uid, title, body))
        db.commit()
        return uid

def test_subscribe_and_feed_order(client, auth, app):
    aid = create_user_and_post(app, "author1", "Пост 1")
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO post (author_id, title, body) VALUES (?, ?, ?)", (aid, "Пост 2", "Текст"))
        db.commit()
    auth.login()
    res = client.post(f"/subscriptions/{aid}/subscribe", follow_redirects=True)
    assert "Вы подписались на автора author1." in res.get_data(as_text=True)
    html = client.get("/subscriptions/feed").get_data(as_text=True)
    assert html.index("Пост 2") < html.index("Пост 1")

def test_duplicate_and_self_subscription(client, auth, app):
    aid = create_user_and_post(app, "author2", "Пост 2")
    auth.login()
    client.post(f"/subscriptions/{aid}/subscribe")
    r1 = client.post(f"/subscriptions/{aid}/subscribe", follow_redirects=True)
    assert "Вы уже подписаны на автора author2." in r1.get_data(as_text=True)
    r2 = client.post("/subscriptions/1/subscribe", follow_redirects=True)
    assert "Нельзя подписаться на самого себя." in r2.get_data(as_text=True)

def test_unsubscribe_clears_feed(client, auth, app):
    aid = create_user_and_post(app, "author3", "Скрываемый пост")
    auth.login()
    client.post(f"/subscriptions/{aid}/subscribe")
    client.post(f"/subscriptions/{aid}/unsubscribe")
    assert "Скрываемый пост" not in client.get("/subscriptions/feed").get_data(as_text=True)

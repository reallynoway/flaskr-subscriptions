import sqlite3
from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort
from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint("subscriptions", __name__, url_prefix="/subscriptions")

def get_subscribed_author_ids(user_id):
    if user_id is None:
        return set()
    rows = get_db().execute(
        "SELECT author_id FROM subscriptions WHERE subscriber_id = ?", (user_id,)
    ).fetchall()
    return {row["author_id"] for row in rows}

def get_feed_posts(user_id):
    return get_db().execute(
        "SELECT p.id, p.title, p.body, p.created, p.author_id, u.username"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " JOIN subscriptions s ON p.author_id = s.author_id"
        " WHERE s.subscriber_id = ? ORDER BY p.created DESC, p.id DESC",
        (user_id,),
    ).fetchall()

@bp.route("/feed")
@login_required
def feed():
    posts = get_feed_posts(g.user["id"])
    subscribed_ids = get_subscribed_author_ids(g.user["id"])
    return render_template("subscriptions/feed.html", posts=posts, subscribed_ids=subscribed_ids)

@bp.route("/<int:author_id>/subscribe", methods=("POST",))
@login_required
def subscribe(author_id):
    db = get_db()
    author = db.execute("SELECT id, username FROM user WHERE id = ?", (author_id,)).fetchone()
    if author is None:
        abort(404, f"Автор с id {author_id} не найден.")
    if author_id == g.user["id"]:
        flash("Нельзя подписаться на самого себя.")
        return redirect(request.referrer or url_for("blog.index"))
    try:
        db.execute("INSERT INTO subscriptions (subscriber_id, author_id) VALUES (?, ?)", (g.user["id"], author_id))
        db.commit()
        flash(f"Вы подписались на автора {author['username']}.")
    except sqlite3.IntegrityError:
        db.rollback()
        flash(f"Вы уже подписаны на автора {author['username']}.")
    return redirect(request.referrer or url_for("blog.index"))

@bp.route("/<int:author_id>/unsubscribe", methods=("POST",))
@login_required
def unsubscribe(author_id):
    db = get_db()
    author = db.execute("SELECT id, username FROM user WHERE id = ?", (author_id,)).fetchone()
    if author is None:
        abort(404, f"Автор с id {author_id} не найден.")
    cursor = db.execute("DELETE FROM subscriptions WHERE subscriber_id = ? AND author_id = ?", (g.user["id"], author_id))
    db.commit()
    if cursor.rowcount > 0:
        flash(f"Вы отписались от автора {author['username']}.")
    else:
        flash("Подписка не найдена.")
    return redirect(request.referrer or url_for("blog.index"))

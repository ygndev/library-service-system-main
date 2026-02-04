from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _create_member(full_name: str = "Test User", email: str = "test@example.com"):
    resp = client.post("/members", json={"full_name": full_name, "email": email})
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_book(title: str = "Test Book", author: str = "Author", isbn: str = "978-0000000001", total_copies: int = 2):
    resp = client.post(
        "/books",
        json={"title": title, "author": author, "isbn": isbn, "total_copies": total_copies},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_borrow_success_decreases_available_copies():
    member_id = _create_member(email="borrow1@example.com")
    book_id = _create_book(isbn="978-0000000011", total_copies=2)
    book_before = client.get(f"/books/{book_id}").json()
    assert book_before["available_copies"] == 2
    resp = client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    assert resp.status_code == 200
    data = resp.json()
    assert data["member_id"] == member_id
    assert data["book_id"] == book_id
    assert data["borrowed_at"] is not None
    assert data["due_date"] is not None
    assert data["returned_at"] is None
    book_after = client.get(f"/books/{book_id}").json()
    assert book_after["available_copies"] == 1


def test_borrow_fails_when_no_copies():
    member_id = _create_member(email="borrow2@example.com")
    book_id = _create_book(isbn="978-0000000022", total_copies=1)
    client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    resp = client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    assert resp.status_code == 400
    assert "copies" in resp.json().get("detail", "").lower() or "available" in resp.json().get("detail", "").lower()


def test_return_success_increases_available_copies():
    member_id = _create_member(email="return1@example.com")
    book_id = _create_book(isbn="978-0000000033", total_copies=1)
    borrow_resp = client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    assert borrow_resp.status_code == 200
    loan_id = borrow_resp.json()["id"]
    book_after_borrow = client.get(f"/books/{book_id}").json()
    assert book_after_borrow["available_copies"] == 0
    return_resp = client.post("/loans/return", json={"loan_id": loan_id})
    assert return_resp.status_code == 200
    assert return_resp.json()["returned_at"] is not None
    book_after_return = client.get(f"/books/{book_id}").json()
    assert book_after_return["available_copies"] == 1


def test_return_fails_if_already_returned():
    member_id = _create_member(email="return2@example.com")
    book_id = _create_book(isbn="978-0000000044", total_copies=1)
    borrow_resp = client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    loan_id = borrow_resp.json()["id"]
    client.post("/loans/return", json={"loan_id": loan_id})
    resp = client.post("/loans/return", json={"loan_id": loan_id})
    assert resp.status_code == 400
    assert "already" in resp.json().get("detail", "").lower() or "returned" in resp.json().get("detail", "").lower()


def test_list_loans():
    member_id = _create_member(email="list1@example.com")
    book_id = _create_book(isbn="978-0000000055")
    client.post("/loans/borrow", json={"member_id": member_id, "book_id": book_id})
    resp = client.get("/loans")
    assert resp.status_code == 200
    items = resp.json()
    assert isinstance(items, list)
    assert len(items) >= 1
    ids = [x["id"] for x in items]
    assert any(x["book_id"] == book_id and x["member_id"] == member_id for x in items)


def test_list_member_loans_only_returns_that_member():
    member_a_id = _create_member(email="memberA@example.com")
    member_b_id = _create_member(email="memberB@example.com")
    book_id = _create_book(isbn="978-0000000066")
    client.post("/loans/borrow", json={"member_id": member_a_id, "book_id": book_id})
    resp_a = client.get(f"/members/{member_a_id}/loans")
    resp_b = client.get(f"/members/{member_b_id}/loans")
    assert resp_a.status_code == 200
    assert resp_b.status_code == 200
    loans_a = resp_a.json()
    loans_b = resp_b.json()
    assert len(loans_a) >= 1
    assert all(l["member_id"] == member_a_id for l in loans_a)
    assert all(l["member_id"] == member_b_id for l in loans_b)
    assert len(loans_b) == 0

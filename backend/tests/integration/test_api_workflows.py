def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_tc01_unauthorized_and_inactive_requests_rejected(client, seeded_data):
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    assert client.get("/api/v1/auth/me", headers=auth_header("invalid.jwt.token")).status_code == 401
    assert (
        client.get("/api/v1/dashboard/summary", headers=auth_header(seeded_data["inactive_token"])).status_code == 403
    )


def test_tc02_tc04_tc05_tc06_catalogue_and_custom_models(client, seeded_data):
    headers = auth_header(seeded_data["owner_token"])
    vivo_id = seeded_data["vivo"].id

    # TC-02: Selecting Vivo returns only Vivo models
    resp = client.get(f"/api/v1/brands/{vivo_id}/models", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert {item["model_name"] for item in data["items"]} == {"V40", "V30"}

    # TC-04: Add missing custom model
    create_resp = client.post(
        "/api/v1/models",
        headers=headers,
        json={"brand_id": vivo_id, "model_name": "Vivo Y100 Custom", "is_custom": True},
    )
    assert create_resp.status_code == 201
    custom_model = create_resp.json()
    assert custom_model["is_custom"] is True

    # TC-05: Duplicate model prevented (409)
    dup_resp = client.post(
        "/api/v1/models",
        headers=headers,
        json={"brand_id": vivo_id, "model_name": "  vivo  y100 custom ", "is_custom": True},
    )
    assert dup_resp.status_code == 409

    # TC-06: CSV import preserves custom models & existing IDs
    csv_payload = (
        "Retail Branding,Marketing Name,Model,Device\n"
        "Vivo,Vivo Y100 Custom,V2239,y100\n"
        "Vivo,Vivo X200,V2405,x200\n"
    ).encode("utf-8")
    import_resp = client.post(
        "/api/v1/catalogue/import",
        headers=headers,
        data={"source_name": "test_sync"},
        files={"file": ("models.csv", csv_payload, "text/csv")},
    )
    assert import_resp.status_code == 200
    stats = import_resp.json()
    assert stats["inserted_count"] == 1
    assert stats["skipped_count"] == 1

    models_after = client.get(f"/api/v1/brands/{vivo_id}/models", headers=headers).json()
    names = {m["model_name"] for m in models_after["items"]}
    assert "Vivo Y100 Custom" in names
    assert "Vivo X200" in names


def test_tc07_to_tc12_and_tc20_repair_payment_recycle_conflict(client, seeded_data):
    emp_headers = auth_header(seeded_data["employee_token"])
    owner_headers = auth_header(seeded_data["owner_token"])

    # TC-07: Create repair transaction with advance payment
    create_payload = {
        "customer": {
            "full_name": "Aarav Sharma",
            "phone": "+91 98765 43210",
            "address": "Lal Bangla, Kanpur",
        },
        "device": {
            "model_id": seeded_data["vivo_v40"].id,
            "imei_1": "356938035643809",
            "colour": "Titanium Blue",
        },
        "estimated_amount": "2500.00",
        "agreed_amount": "2500.00",
        "services": [
            {
                "category_id": seeded_data["cat_display"].id,
                "description": "Original display assembly",
                "quantity": 1,
                "unit_price": "2500.00",
            }
        ],
        "advance_payment": {
            "amount": "500.00",
            "payment_method": "upi",
            "idempotency_key": "adv-key-001",
        },
    }
    r_resp = client.post("/api/v1/repairs", headers=emp_headers, json=create_payload)
    assert r_resp.status_code == 201
    repair = r_resp.json()
    assert repair["repair_reference"].startswith("NMR-")
    assert repair["net_paid"] == "500.00"
    assert repair["balance_due"] == "2000.00"
    assert repair["payment_status"] == "partially_paid"
    repair_id = repair["id"]

    # Duplicate device IMEI lookup detects active repair
    lookup_resp = client.post(
        "/api/v1/devices/lookup",
        headers=emp_headers,
        json={"imei": "356938035643809"},
    )
    assert lookup_resp.status_code == 200
    assert lookup_resp.json()["has_active_repair"] is True

    # TC-08: Record partial payment
    p_resp = client.post(
        "/api/v1/payments",
        headers=emp_headers,
        json={
            "repair_id": repair_id,
            "amount": "1000.00",
            "payment_method": "cash",
            "idempotency_key": "pay-key-002",
        },
    )
    assert p_resp.status_code == 201

    # TC-09: Duplicate idempotent payment prevented
    dup_p_resp = client.post(
        "/api/v1/payments",
        headers=emp_headers,
        json={
            "repair_id": repair_id,
            "amount": "1000.00",
            "payment_method": "cash",
            "idempotency_key": "pay-key-002",
        },
    )
    assert dup_p_resp.status_code == 409

    # TC-10: Complete repair -> balance remains visible, and invalid status transitions rejected
    st_resp = client.patch(
        f"/api/v1/repairs/{repair_id}/status",
        headers=emp_headers,
        json={"new_status": "completed"},
    )
    assert st_resp.status_code == 200

    invalid_st = client.patch(
        f"/api/v1/repairs/{repair_id}/status",
        headers=emp_headers,
        json={"new_status": "received"},
    )
    assert invalid_st.status_code == 422

    completed = client.get(f"/api/v1/repairs/{repair_id}", headers=emp_headers).json()
    assert completed["status"] == "completed"
    assert completed["balance_due"] == "1000.00"
    assert completed["payment_status"] == "partially_paid"

    # TC-20: Optimistic concurrency conflict check
    stale_version = completed["version"] - 1
    conflict_resp = client.patch(
        f"/api/v1/repairs/{repair_id}",
        headers=emp_headers,
        json={"agreed_amount": "2600.00", "expected_version": stale_version},
    )
    assert conflict_resp.status_code == 409

    # Valid update increments version
    ok_edit = client.patch(
        f"/api/v1/repairs/{repair_id}",
        headers=emp_headers,
        json={"agreed_amount": "2500.00", "expected_version": completed["version"]},
    )
    assert ok_edit.status_code == 200
    assert ok_edit.json()["version"] == completed["version"] + 1

    # TC-13: Export filtered records (CSV, Excel, PDF)
    for fmt in ("csv", "excel", "pdf"):
        exp = client.get(f"/api/v1/reports/export?format={fmt}&status=completed", headers=emp_headers)
        assert exp.status_code == 200
        assert len(exp.content) > 50

    # TC-11 & TC-12: Soft delete repair and restore from recycle bin
    del_resp = client.delete(f"/api/v1/repairs/{repair_id}", headers=emp_headers)
    assert del_resp.status_code == 204
    assert client.get(f"/api/v1/repairs/{repair_id}", headers=emp_headers).status_code == 404

    rb_list = client.get("/api/v1/recycle-bin", headers=emp_headers).json()
    assert any(item["entity_id"] == repair_id for item in rb_list)

    restore_resp = client.post(
        "/api/v1/recycle-bin/restore",
        headers=emp_headers,
        json={"entity_type": "repair_job", "entity_id": repair_id},
    )
    assert restore_resp.status_code == 200
    assert client.get(f"/api/v1/repairs/{repair_id}", headers=emp_headers).status_code == 200

    # Owner can view audit logs
    audit_resp = client.get("/api/v1/audit-logs", headers=owner_headers)
    assert audit_resp.status_code == 200
    assert audit_resp.json()["total"] >= 4


def test_tc18_privilege_escalation_blocked(client, seeded_data):
    emp_headers = auth_header(seeded_data["employee_token"])
    tech_headers = auth_header(seeded_data["tech_token"])

    # Employee cannot access owner-only routes
    assert client.get("/api/v1/audit-logs", headers=emp_headers).status_code == 403
    assert client.get("/api/v1/backups", headers=emp_headers).status_code == 403
    assert client.post("/api/v1/backups", headers=emp_headers).status_code == 403
    assert (
        client.patch("/api/v1/settings", headers=emp_headers, json={"shop_name": "Hacked"}).status_code == 403
    )

    # Technician cannot access financial/reports routes
    assert client.get("/api/v1/payments", headers=tech_headers).status_code == 403
    assert client.get("/api/v1/reports/collections", headers=tech_headers).status_code == 403


def test_staff_can_add_missing_brand_and_service_category(client, seeded_data):
    emp_headers = auth_header(seeded_data["employee_token"])

    brand_resp = client.post(
        "/api/v1/brands",
        headers=emp_headers,
        json={"brand_name": "CMF by Nothing", "is_active": True},
    )
    assert brand_resp.status_code == 201
    assert brand_resp.json()["brand_name"] == "CMF by Nothing"

    brands_list = client.get("/api/v1/brands", headers=emp_headers).json()
    assert any(b["brand_name"] == "CMF by Nothing" for b in brands_list)

    svc_resp = client.post(
        "/api/v1/services",
        headers=emp_headers,
        json={"service_name": "Face ID Flex Repair", "default_price": "1800.00", "is_active": True},
    )
    assert svc_resp.status_code == 201
    assert svc_resp.json()["service_name"] == "Face ID Flex Repair"

    svc_list = client.get("/api/v1/services", headers=emp_headers).json()
    assert any(s["service_name"] == "Face ID Flex Repair" for s in svc_list)


def test_tc14_backup_failure_logged_without_crashing_valid_logs(client, seeded_data, monkeypatch):
    owner_headers = auth_header(seeded_data["owner_token"])

    from app.integrations.supabase_storage import SupabaseStorageClient

    def failing_upload(self, storage_path: str, payload: bytes, content_type: str = "application/octet-stream"):
        raise RuntimeError("Simulated storage upload timeout")

    monkeypatch.setattr(SupabaseStorageClient, "upload_bytes", failing_upload)
    resp = client.post("/api/v1/backups", headers=owner_headers, json={"backup_type": "manual"})
    assert resp.status_code == 503

    logs = client.get("/api/v1/backups", headers=owner_headers).json()
    assert len(logs) == 1
    assert logs[0]["status"] == "failed"
    assert "Simulated storage upload timeout" in logs[0]["error_message"]


def test_export_customers_pdf_with_month_year_filter(client, seeded_data):
    emp_headers = auth_header(seeded_data["employee_token"])
    cust_resp = client.post(
        "/api/v1/customers",
        headers=emp_headers,
        json={
            "full_name": "Ankit Tiwari",
            "phone": "9988776655",
            "address": "Lal Bangla, Kanpur",
        },
    )
    assert cust_resp.status_code == 201

    all_pdf = client.get("/api/v1/customers/export/pdf", headers=emp_headers)
    assert all_pdf.status_code == 200
    assert all_pdf.headers["content-type"].startswith("application/pdf")
    assert all_pdf.content.startswith(b"%PDF")

    from datetime import datetime, timezone

    now = datetime.now(timezone.utc)
    filtered_pdf = client.get(
        f"/api/v1/customers/export/pdf?month={now.month}&year={now.year}",
        headers=emp_headers,
    )
    assert filtered_pdf.status_code == 200
    assert filtered_pdf.content.startswith(b"%PDF")


def test_download_repair_bill_pdf(client, seeded_data):
    emp_headers = auth_header(seeded_data["employee_token"])
    cust_resp = client.post(
        "/api/v1/customers",
        headers=emp_headers,
        json={"full_name": "Rohit Sharma", "phone": "9812345678", "address": "Kanpur"},
    )
    assert cust_resp.status_code == 201
    cust_id = cust_resp.json()["id"]

    repair_resp = client.post(
        "/api/v1/repairs",
        headers=emp_headers,
        json={
            "customer_id": cust_id,
            "device": {
                "model_id": str(seeded_data["vivo_v40"].id),
                "imei_1": "356938035643809",
                "colour": "Titanium Blue",
            },
            "estimated_amount": "2500.00",
            "agreed_amount": "2500.00",
            "advance_payment": {
                "amount": "1000.00",
                "payment_method": "upi",
                "idempotency_key": "bill-pdf-test-adv-1",
            },
            "services": [
                {
                    "category_id": str(seeded_data["cat_display"].id),
                    "description": "Display replacement",
                    "quantity": 1,
                    "unit_price": "2500.00",
                }
            ],
        },
    )
    assert repair_resp.status_code == 201
    repair_id = repair_resp.json()["id"]

    bill_resp = client.get(f"/api/v1/repairs/{repair_id}/bill/pdf", headers=emp_headers)
    assert bill_resp.status_code == 200
    assert bill_resp.headers["content-type"].startswith("application/pdf")
    assert "Nanu_Bill_" in bill_resp.headers.get("content-disposition", "")
    assert bill_resp.content.startswith(b"%PDF")

    missing_resp = client.get(
        "/api/v1/repairs/00000000-0000-0000-0000-000000000099/bill/pdf",
        headers=emp_headers,
    )
    assert missing_resp.status_code == 404

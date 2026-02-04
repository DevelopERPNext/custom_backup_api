import frappe
from frappe.utils.backups import new_backup

import os
from datetime import datetime

import io
import zipfile




# -------------------------------------------------------



# @frappe.whitelist()
# def pos_create_backup_2(with_files=1):
#     new_backup(ignore_files=0 if int(with_files) else 1)
#     return {"message": "Backup Triggered"}

# -------------------------------------------------------

@frappe.whitelist()
def pos_create_backup_2(with_files=1, keep_last=1):
    backups_dir = frappe.get_site_path("private", "backups")

    for name in os.listdir(backups_dir):
        path = os.path.join(backups_dir, name)
        if os.path.isfile(path):
            os.remove(path)

    new_backup(ignore_files=0 if int(with_files) else 1)

    return {"message": "Backup Triggered"}





@frappe.whitelist()
def list_backups(limit=20):
    backups_dir = frappe.get_site_path("private", "backups")

    files = []
    for name in os.listdir(backups_dir):
        path = os.path.join(backups_dir, name)
        if os.path.isfile(path):
            files.append({
                "file_name": name,
                "file_url": f"/private/backups/{name}",
                "creation": datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S"),
                "file_size": os.path.getsize(path)
            })

    files.sort(key=lambda x: x["creation"], reverse=True)
    return files[:limit]






@frappe.whitelist()
def download_backup(file_name=None, file_url=None, mode=None):
    backups_dir = frappe.get_site_path("private", "backups")

    if (not file_name and not file_url) or (mode == "all") or (file_name == "all"):
        files = []
        for name in os.listdir(backups_dir):
            path = os.path.join(backups_dir, name)
            if os.path.isfile(path):
                files.append(path)

        if not files:
            frappe.throw("No backups found")

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in files:
                zf.write(path, arcname=os.path.basename(path))

        zip_buffer.seek(0)
        zip_name = f"all_backups_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"

        frappe.response["filename"] = zip_name
        frappe.response["filecontent"] = zip_buffer.getvalue()
        frappe.response["type"] = "download"
        return

    if not file_name and file_url:
        file_name = os.path.basename(file_url)

    if not file_name:
        frappe.throw("file_name is required")

    file_name = os.path.basename(file_name)
    path = os.path.join(backups_dir, file_name)

    if not os.path.isfile(path):
        frappe.throw("Backup file not found")

    with open(path, "rb") as f:
        content = f.read()

    frappe.response["filename"] = file_name
    frappe.response["filecontent"] = content
    frappe.response["type"] = "download"







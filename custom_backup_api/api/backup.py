import frappe
from frappe.utils.backups import new_backup

import os
from datetime import datetime


@frappe.whitelist()
def pos_create_backup_2(with_files=1):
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
def download_backup(file_name):
    file_name = os.path.basename(file_name)

    backups_dir = frappe.get_site_path("private", "backups")
    path = os.path.join(backups_dir, file_name)

    if not os.path.isfile(path):
        frappe.throw("Backup file not found")

    with open(path, "rb") as f:
        content = f.read()

    frappe.response["filename"] = file_name
    frappe.response["filecontent"] = content
    frappe.response["type"] = "download"




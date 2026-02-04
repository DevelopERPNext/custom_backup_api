import frappe
from frappe.utils.backups import new_backup

@frappe.whitelist()
def pos_create_backup_2(with_files=1):
    new_backup(ignore_files=0 if int(with_files) else 1)
    return {"message": "Backup Triggered"}

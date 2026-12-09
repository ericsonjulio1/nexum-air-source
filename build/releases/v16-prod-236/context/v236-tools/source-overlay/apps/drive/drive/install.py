import frappe


def after_install():
    index_check = frappe.db.sql("""SHOW INDEX FROM `tabDrive File` WHERE Key_name = 'drive_file_title_fts_idx'""")
    if not index_check:
        # Nexum: frappe 16.61 runs after_install before the install commit, so a bare DDL here raises ImplicitCommitError;
        # sql_ddl commits first, then runs the same ALTER (as helpdesk's installer does).
        frappe.db.sql_ddl("""ALTER TABLE `tabDrive File` ADD FULLTEXT INDEX drive_file_title_fts_idx (title)""")

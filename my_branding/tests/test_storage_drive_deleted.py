"""v235 (lead ruling R2): Drive rows deleted forever (is_active = -1) never count toward the storage quota.

drive 0.4.5's daily purge keeps them 30 days (0.4.4 dropped them at the next run). Pure python: the
quota check runs on a fake adapter and storage._used_bytes on a fake frappe module. The real
MariaDB form is in test_storage_transactions (native).
    python3 -m unittest my_branding.tests.test_storage_drive_deleted     (from the repo root)
"""
import importlib.util
import os
import re
import sys
import types
import unittest
from unittest.mock import patch

from my_branding import storage_quota

ROWS = {"tabFile": [(80, None)], "tabDrive File": [(10, 1), (5, 0), (40, -1)]}  # (file_size, is_active)


def total(query):
	"""SUM(file_size) as MariaDB would answer the quota queries, honouring an is_active filter."""
	table = re.search(r"FROM `(tab[^`]+)`", query).group(1)
	rows = ROWS[table]
	if re.search(r"WHERE is_active >= 0", query):
		rows = [r for r in rows if r[1] >= 0]
	return sum(size for size, _ in rows)


class Callbacks:
	def __init__(self):
		self.items = []

	def add(self, fn):
		self.items.append(fn)


class Adapter:
	def __init__(self):
		self.after_commit, self.after_rollback, self.queries = Callbacks(), Callbacks(), []

	def sql(self, query, values=None):
		self.queries.append(query)
		if query == "SELECT DATABASE()":
			return [("site",)]
		if "GET_LOCK" in query or "RELEASE_LOCK" in query:
			return [(1,)]
		return [(total(query),)]

	def table_exists(self, name):
		return True


class TestQuotaCheck(unittest.TestCase):
	def test_deleted_forever_rows_are_not_counted_trashed_ones_are(self):
		# used = 80 File + 10 live + 5 trashed = 95; the 40 deleted forever do not count
		self.assertTrue(storage_quota.check_and_hold(Adapter(), 5, 100))
		self.assertFalse(storage_quota.check_and_hold(Adapter(), 6, 100))

	def test_drive_query_filters_and_stays_a_locking_current_read(self):
		db = Adapter()
		storage_quota.check_and_hold(db, 1, 100)
		(drive,) = [q for q in db.queries if "`tabDrive File`" in q]
		self.assertIn("WHERE is_active >= 0", drive)
		self.assertTrue(drive.endswith(" FOR UPDATE"))
		self.assertTrue(drive.startswith("SET STATEMENT innodb_snapshot_isolation=OFF FOR "))


class TestDisplayedUsage(unittest.TestCase):
	def test_used_bytes_leaves_deleted_forever_rows_out(self):
		frappe = types.ModuleType("frappe")
		frappe._ = lambda s, *a: s
		utils = types.ModuleType("frappe.utils")
		utils.cint = int
		frappe.utils = utils
		frappe.cache = types.SimpleNamespace(get_value=lambda k: None, set_value=lambda *a, **k: None)
		frappe.db = types.SimpleNamespace(sql=lambda q, *a, **k: [(total(q),)], table_exists=lambda n: True)
		path = os.path.join(os.path.dirname(__file__), "..", "storage.py")
		with patch.dict(sys.modules, {"frappe": frappe, "frappe.utils": utils}):
			spec = importlib.util.spec_from_file_location("nx_storage_under_test", path)
			mod = importlib.util.module_from_spec(spec)
			spec.loader.exec_module(mod)
			self.assertEqual(mod._used_bytes(exact=True), 95)


if __name__ == "__main__":
	unittest.main()

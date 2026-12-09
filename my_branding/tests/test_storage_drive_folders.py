"""DRIVEUSED-01 (v236): Drive folder rows never count toward the storage quota.

drive 0.4.5 keeps a running total in every folder row: an upload adds the file's size to its
folder and to every folder above it, up to and including the team's home folder
(drive/utils/__init__.py:262-270, called from drive/api/files.py:147; a move does the same at
drive_file.py:167-169). Summing every Drive File row counted a 1 MiB file in Home as 2 MiB, one
folder down as 3 MiB, and so on. Only the files' own rows (is_group = 0) are the user's storage.

Pure python: the real DRIVE_USED_SQL runs on sqlite3, which accepts MariaDB's backtick quoting.
The quota check's MariaDB-only current-read wrapper (SET STATEMENT ... FOR UPDATE) is checked,
then stripped. The real MariaDB form is in test_storage_transactions (native).
    python3 -m unittest my_branding.tests.test_storage_drive_folders     (from the repo root)
"""
import importlib.util
import os
import sqlite3
import sys
import types
import unittest
from unittest.mock import patch

from my_branding import storage_quota

MIB = 1024 * 1024
CURRENT_READ = "SET STATEMENT innodb_snapshot_isolation=OFF FOR "
LOCKING = " FOR UPDATE"


class Drive:
	"""A Drive File table that drive 0.4.5's own code paths would leave behind."""

	def __init__(self):
		self.db = sqlite3.connect(":memory:")
		self.db.execute("CREATE TABLE `tabFile` (name TEXT PRIMARY KEY, file_size INTEGER)")
		self.db.execute(
			"CREATE TABLE `tabDrive File` (name TEXT PRIMARY KEY, parent_entity TEXT,"
			" is_group INTEGER NOT NULL DEFAULT 0, is_active INTEGER NOT NULL DEFAULT 1,"
			" is_link INTEGER NOT NULL DEFAULT 0, file_size INTEGER)"
		)
		self.folder("home", None)  # the team's home folder: the root, parent_entity not set

	def sql(self, query):
		return self.db.execute(query).fetchall()

	def row(self, name):
		return self.db.execute(
			"SELECT parent_entity, file_size FROM `tabDrive File` WHERE name = ?", (name,)
		).fetchone()

	def folder(self, name, parent):
		# create_folder: is_group = 1, size 0 until something is uploaded under it
		self.db.execute(
			"INSERT INTO `tabDrive File` (name, parent_entity, is_group, file_size) VALUES (?, ?, 1, 0)",
			(name, parent),
		)

	def upload(self, name, parent, size):
		# drive/api/files.py:132-147: create_drive_file, then update_file_size(parent, size)
		self.db.execute(
			"INSERT INTO `tabDrive File` (name, parent_entity, file_size) VALUES (?, ?, ?)", (name, parent, size)
		)
		self._update_file_size(parent, size)

	def _update_file_size(self, entity, delta):
		# drive/utils/__init__.py:262-270: the folder and every folder above it, root included
		while entity:
			self.db.execute("UPDATE `tabDrive File` SET file_size = file_size + ? WHERE name = ?", (delta, entity))
			entity = self.row(entity)[0]

	def link(self, name, parent):
		# drive/api/files.py:447-461: a web link row, no file_size set
		self.db.execute(
			"INSERT INTO `tabDrive File` (name, parent_entity, is_link) VALUES (?, ?, 1)", (name, parent)
		)

	def trash(self, name):
		# drive/api/files.py:802-811: only this row goes inactive; only its own folder shrinks
		parent, size = self.row(name)
		self.db.execute("UPDATE `tabDrive File` SET is_active = 0 WHERE name = ?", (name,))
		self.db.execute("UPDATE `tabDrive File` SET file_size = file_size - ? WHERE name = ?", (size, parent))

	def delete_forever(self, name):
		# drive_file.py:255-258: the row and everything under it become is_active = -1
		self.db.execute("UPDATE `tabDrive File` SET is_active = -1 WHERE name = ?", (name,))
		for (child,) in self.sql(f"SELECT name FROM `tabDrive File` WHERE parent_entity = '{name}'"):
			self.delete_forever(child)


class Callbacks:
	def __init__(self):
		self.items = []

	def add(self, fn):
		self.items.append(fn)


class Adapter:
	"""Frappe's MariaDB adapter as check_and_hold uses it; the aggregates run on the Drive table."""

	def __init__(self, drive):
		self.drive = drive
		self.after_commit, self.after_rollback = Callbacks(), Callbacks()
		self.reads = []  # (query as sent, its result)

	def sql(self, query, values=None):
		if query == "SELECT DATABASE()":
			return [("site",)]
		if "GET_LOCK" in query or "RELEASE_LOCK" in query:
			return [(1,)]
		if not (query.startswith(CURRENT_READ) and query.endswith(LOCKING)):
			raise AssertionError("quota aggregate is not a locking current read: " + query)
		result = self.drive.sql(query[len(CURRENT_READ) : -len(LOCKING)])
		self.reads.append((query, result[0][0]))
		return result

	def table_exists(self, name):
		return True


def quota_used(drive):
	"""Bytes check_and_hold counts as already stored (tabFile plus Drive)."""
	db = Adapter(drive)
	storage_quota.check_and_hold(db, 0, 1 << 62)
	return sum(value for _, value in db.reads)


def displayed_used(drive):
	"""storage._used_bytes(exact=True) on a fake frappe whose database is the Drive table."""
	frappe = types.ModuleType("frappe")
	frappe._ = lambda s, *a: s
	utils = types.ModuleType("frappe.utils")
	utils.cint = int
	frappe.utils = utils
	frappe.cache = types.SimpleNamespace(get_value=lambda k: None, set_value=lambda *a, **k: None)
	frappe.db = types.SimpleNamespace(sql=lambda q, *a, **k: drive.sql(q), table_exists=lambda n: True)
	path = os.path.join(os.path.dirname(__file__), "..", "storage.py")
	with patch.dict(sys.modules, {"frappe": frappe, "frappe.utils": utils}):
		spec = importlib.util.spec_from_file_location("nx_storage_folders_under_test", path)
		mod = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(mod)
		assert mod.DRIVE_USED_SQL is storage_quota.DRIVE_USED_SQL  # one constant for both callers
		return mod._used_bytes(exact=True)


class TestDriveFoldersDoNotCount(unittest.TestCase):
	def new_drive(self):
		drive = Drive()
		self.addCleanup(drive.db.close)
		return drive

	def assertUsed(self, drive, expected):
		self.assertEqual(quota_used(drive), expected, "quota check")
		self.assertEqual(displayed_used(drive), expected, "displayed usage")

	def test_file_in_home_counts_once(self):
		drive = self.new_drive()
		drive.upload("f", "home", MIB)
		self.assertEqual(drive.row("home")[1], MIB)  # Drive's own running total in the folder row
		self.assertUsed(drive, MIB)  # not 2 MiB

	def test_file_in_nested_folders_counts_once(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.folder("b", "a")
		drive.upload("in-a", "a", MIB)
		self.assertUsed(drive, MIB)  # not 3 MiB (file + a + home)
		drive.upload("in-b", "b", MIB)
		self.assertUsed(drive, 2 * MIB)  # not 7 MiB

	def test_trashed_files_still_count(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.upload("f", "a", MIB)
		drive.trash("f")
		self.assertUsed(drive, MIB)

	def test_files_in_a_trashed_folder_still_count_once(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.folder("b", "a")
		drive.upload("f", "b", MIB)
		drive.trash("b")  # b is_active = 0, f stays is_active = 1
		self.assertUsed(drive, MIB)

	def test_files_deleted_forever_do_not_count(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.upload("keep", "a", MIB)
		drive.upload("gone", "a", 3 * MIB)
		drive.trash("gone")
		drive.delete_forever("gone")
		self.assertUsed(drive, MIB)

	def test_a_folder_deleted_forever_frees_everything_in_it(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.folder("b", "a")
		drive.upload("f1", "a", MIB)
		drive.upload("f2", "b", MIB)
		drive.upload("keep", "home", MIB)
		drive.trash("a")
		drive.delete_forever("a")
		self.assertUsed(drive, MIB)

	def test_folders_and_links_never_count(self):
		drive = self.new_drive()
		drive.folder("a", "home")
		drive.link("l", "a")
		# A folder total that drifted (trash only shrinks the nearest folder) is still not storage
		drive.db.execute("UPDATE `tabDrive File` SET file_size = 5 * 1048576 WHERE is_group = 1")
		self.assertUsed(drive, 0)

	def test_classic_files_and_drive_files_add_up(self):
		# Drive keeps team files on disk without File records (drive/overrides/file.py:24-26)
		drive = self.new_drive()
		drive.db.execute("INSERT INTO `tabFile` VALUES ('attachment', 80)")
		drive.folder("a", "home")
		drive.upload("f", "a", MIB)
		self.assertUsed(drive, 80 + MIB)
		limit = 2 * MIB
		self.assertTrue(storage_quota.check_and_hold(Adapter(drive), limit - 80 - MIB, limit))
		self.assertFalse(storage_quota.check_and_hold(Adapter(drive), limit - 80 - MIB + 1, limit))

	def test_quota_check_runs_the_shared_constant_as_a_locking_current_read(self):
		drive = self.new_drive()
		db = Adapter(drive)
		storage_quota.check_and_hold(db, 1, 100)
		(drive_read,) = [q for q, _ in db.reads if "`tabDrive File`" in q]
		self.assertEqual(drive_read, CURRENT_READ + storage_quota.DRIVE_USED_SQL + LOCKING)


if __name__ == "__main__":
	unittest.main()

import os
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from repositories.database import DatabaseManager


class TestDatabaseManagerSingleton(unittest.TestCase):
    def setUp(self):
        with DatabaseManager._lock:
            DatabaseManager._instance = None

    def tearDown(self):
        with DatabaseManager._lock:
            DatabaseManager._instance = None

    def test_reuses_the_same_instance(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = os.path.join(directory, 'atm.db')
            first = DatabaseManager(db_path)
            second = DatabaseManager(os.path.join(directory, 'other.db'))

            self.assertIs(first, second)
            self.assertEqual(second.db_path, db_path)

    def test_concurrent_creation_returns_the_same_instance(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = [
                os.path.join(directory, 'atm_{}.db'.format(index))
                for index in range(8)
            ]
            with ThreadPoolExecutor(max_workers=len(paths)) as executor:
                managers = list(executor.map(DatabaseManager, paths))

            self.assertTrue(all(manager is managers[0] for manager in managers))

import unittest

from src.database import DatabaseRepository


class TestDatabaseAdd(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    def test_add_returns_true_on_success(self):
        self.assertTrue(self.repo.add(1, "ivan", "Первый комментарий"))

    def test_add_duplicate_id_raises_value_error(self):
        self.repo.add(1, "ivan", "текст")
        with self.assertRaises(ValueError):
            self.repo.add(1, "other", "другой текст")

    def test_add_invalid_id_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.add("1", "ivan", "текст")

    def test_add_too_long_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "a" * 257, "текст")

    def test_add_too_long_message_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "ivan", "m" * 8097)


class TestDatabaseGetById(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")
        self.repo.add(10, "alice", "hello")

    def tearDown(self):
        self.repo.close()

    def test_get_by_id_returns_record_dict(self):
        record = self.repo.get_by_id(10)
        self.assertEqual(record, {"id": 10, "name": "alice", "message": "hello"})

    def test_get_by_id_missing_returns_none(self):
        self.assertIsNone(self.repo.get_by_id(999))


class TestDatabaseGetByName(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")
        self.repo.add(1, "bob", "first")
        self.repo.add(2, "alice", "second")
        self.repo.add(3, "bob", "third")

    def tearDown(self):
        self.repo.close()

    def test_get_by_name_returns_all_user_records(self):
        records = self.repo.get_by_name("bob")
        self.assertEqual(len(records), 2)
        self.assertEqual([r["id"] for r in records], [1, 3])

    def test_get_by_name_unknown_returns_empty_list(self):
        self.assertEqual(self.repo.get_by_name("nobody"), [])


class TestDatabaseUpdate(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")
        self.repo.add(5, "carol", "old text")

    def tearDown(self):
        self.repo.close()

    def test_update_existing_record_returns_true(self):
        self.assertTrue(self.repo.update(5, "new text"))
        self.assertEqual(self.repo.get_by_id(5)["message"], "new text")

    def test_update_missing_id_returns_false(self):
        self.assertFalse(self.repo.update(999, "new text"))

    def test_update_too_long_message_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.update(5, "m" * 8097)


class TestDatabaseDelete(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")
        self.repo.add(7, "dave", "to delete")

    def tearDown(self):
        self.repo.close()

    def test_delete_existing_record_returns_true(self):
        self.assertTrue(self.repo.delete(7))
        self.assertIsNone(self.repo.get_by_id(7))

    def test_delete_missing_id_returns_false(self):
        self.assertFalse(self.repo.delete(999))


if __name__ == "__main__":
    unittest.main()

import unittest

from selenium import webdriver
from selenium.webdriver.edge.options import Options

from pages.search_filter_page import SearchFilterPage


class TestSearchFilter(unittest.TestCase):
    """UI-тесты Search Filter (Page Object Model)."""

    @classmethod
    def setUpClass(cls):
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1400,1000")
        options.add_argument("--disable-gpu")
        cls.driver = webdriver.Edge(options=options)
        cls.driver.implicitly_wait(10)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def setUp(self):
        self.page = SearchFilterPage(self.driver)
        self.page.open()

    def tearDown(self):
        self.page.clear_all_filters()

    # --- Базовое отображение ---

    def test_all_transactions_displayed_by_default(self):
        self.assertEqual(self.page.get_result_count(), 5)

    # --- Поиск по Payee (input1) ---

    def test_search_by_payee_exact_name(self):
        self.page.enter_payee("HouseRent")
        self.assertEqual(self.page.get_payees(), ["HouseRent"])

    def test_search_by_payee_is_case_insensitive(self):
        self.page.enter_payee("houserent")
        self.assertEqual(self.page.get_payees(), ["HouseRent"])

    def test_search_by_payee_substring_matches_multiple(self):
        self.page.enter_payee("Bill")
        self.assertCountEqual(self.page.get_payees(), ["InternetBill", "InternetBill", "PowerBill"])

    # --- Поиск по Account (input2) ---

    def test_search_by_account_cash(self):
        self.page.select_account("Cash")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r["account"] == "Cash" for r in rows))

    def test_search_by_account_bank_savings(self):
        self.page.select_account("Bank Savings")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["account"] == "Bank Savings" for r in rows))

    # --- Поиск по Type (input3) ---

    def test_search_by_type_expenditure(self):
        self.page.select_type("EXPENDITURE")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r["type"] == "EXPENDITURE" for r in rows))

    def test_search_by_type_income(self):
        self.page.select_type("INCOME")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["payee"], "Salary")

    # --- Поиск по Expenditure Payees (input4) ---

    def test_expenditure_payee_filter_shows_only_expenditures(self):
        self.page.enter_expenditure_payee("Bill")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r["type"] == "EXPENDITURE" for r in rows))
        self.assertCountEqual(self.page.get_payees(), ["InternetBill", "InternetBill", "PowerBill"])

    # --- Комбинация фильтров ---

    def test_combined_account_and_type_filters(self):
        self.page.select_account("Cash")
        self.page.select_type("EXPENDITURE")
        rows = self.page.get_result_rows()
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r["account"] == "Cash" and r["type"] == "EXPENDITURE" for r in rows))

    # --- Пустые результаты и сброс ---

    def test_search_with_no_matches_returns_empty_table(self):
        self.page.enter_payee("NoSuchPayeeXYZ")
        self.assertEqual(self.page.get_result_count(), 0)

    def test_clearing_filters_restores_all_results(self):
        self.page.enter_payee("HouseRent")
        self.assertEqual(self.page.get_result_count(), 1)
        self.page.clear_all_filters()
        self.assertEqual(self.page.get_result_count(), 5)


if __name__ == "__main__":
    unittest.main()

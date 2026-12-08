from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


class SearchFilterPage:
    """Page Object для globalsqa.com/angularJs-protractor/SearchFilter/"""

    URL = "https://www.globalsqa.com/angularJs-protractor/SearchFilter/"

    _PAYEE_INPUT = (By.ID, "input1")
    _ACCOUNT_SELECT = (By.ID, "input2")
    _TYPE_SELECT = (By.ID, "input3")
    _EXPENDITURE_PAYEE_INPUT = (By.ID, "input4")
    _RESULT_ROWS = (By.CSS_SELECTOR, "table.table tbody tr")
    _RESULT_CELLS = (By.TAG_NAME, "td")

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(self.URL)

    def enter_payee(self, name: str):
        self.driver.find_element(*self._PAYEE_INPUT).clear()
        self.driver.find_element(*self._PAYEE_INPUT).send_keys(name)

    def select_account(self, account_name: str):
        Select(self.driver.find_element(*self._ACCOUNT_SELECT)).select_by_visible_text(account_name)

    def select_type(self, type_name: str):
        Select(self.driver.find_element(*self._TYPE_SELECT)).select_by_visible_text(type_name)

    def enter_expenditure_payee(self, name: str):
        self.driver.find_element(*self._EXPENDITURE_PAYEE_INPUT).clear()
        self.driver.find_element(*self._EXPENDITURE_PAYEE_INPUT).send_keys(name)

    def clear_all_filters(self):
        for locator in (self._PAYEE_INPUT, self._EXPENDITURE_PAYEE_INPUT):
            field = self.driver.find_element(*locator)
            field.clear()
        Select(self.driver.find_element(*self._ACCOUNT_SELECT)).select_by_visible_text("All Accounts")
        Select(self.driver.find_element(*self._TYPE_SELECT)).select_by_visible_text("All Types")

    def get_result_rows(self) -> list:
        rows = []
        for row in self.driver.find_elements(*self._RESULT_ROWS):
            cells = [td.text.strip() for td in row.find_elements(*self._RESULT_CELLS)]
            if len(cells) == 5:
                rows.append({
                    "number": cells[0],
                    "account": cells[1],
                    "type": cells[2],
                    "payee": cells[3],
                    "amount": cells[4],
                })
        return rows

    def get_result_count(self) -> int:
        return len(self.get_result_rows())

    def get_payees(self) -> list:
        return [row["payee"] for row in self.get_result_rows()]

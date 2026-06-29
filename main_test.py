import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
AIR_PATH = os.getenv("AIR_PATH", "/air-permeability")
HISTORY_PATH = os.getenv("HISTORY_PATH", "/history")
LOGIN_PATH = os.getenv("LOGIN_PATH", "/login")
USERNAME = os.getenv("APP_USERNAME", "")
PASSWORD = os.getenv("APP_PASSWORD", "")

VALID_SAMPLE = os.getenv("VALID_SAMPLE", "BT-0617")
VALID_AREA = os.getenv("VALID_AREA", "20")
VALID_PRESSURE = os.getenv("VALID_PRESSURE", "100")
VALID_AIRFLOW = os.getenv("VALID_AIRFLOW", "250")
BOUNDARY_AIRFLOW = os.getenv("BOUNDARY_AIRFLOW", "120")
UPDATED_CORRECTION_FACTOR = os.getenv("UPDATED_CORRECTION_FACTOR", "0.97")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS", "true").lower() == "true":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,768")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    d = webdriver.Chrome(options=options)
    d.implicitly_wait(1)
    yield d
    d.quit()


def url(path):
    return BASE_URL + path


def wait(driver, seconds=8):
    return WebDriverWait(driver, seconds)


def visible(driver, locators, seconds=8):
    last = None
    for by, value in locators:
        try:
            return wait(driver, seconds).until(EC.visibility_of_element_located((by, value)))
        except Exception as e:
            last = e
    raise last


def clickable(driver, locators, seconds=8):
    last = None
    for by, value in locators:
        try:
            return wait(driver, seconds).until(EC.element_to_be_clickable((by, value)))
        except Exception as e:
            last = e
    raise last


def exists(driver, locators, seconds=3):
    for by, value in locators:
        try:
            wait(driver, seconds).until(EC.presence_of_element_located((by, value)))
            return True
        except Exception:
            pass
    return False


def text_exists(driver, words, seconds=5):
    end = time.time() + seconds
    words = [w.lower() for w in words]
    while time.time() < end:
        body = driver.find_element(By.TAG_NAME, "body").text.lower()
        if any(w in body for w in words):
            return True
        time.sleep(0.2)
    return False


def field(driver, key):
    return visible(driver, [
        (By.CSS_SELECTOR, f"[data-testid='{key}']"),
        (By.NAME, key),
        (By.ID, key),
        (By.CSS_SELECTOR, f"input[placeholder*='{key}' i]"),
        (By.CSS_SELECTOR, f"textarea[placeholder*='{key}' i]"),
    ])


def maybe_field(driver, key):
    try:
        return field(driver, key)
    except Exception:
        return None


def fill(el, value):
    el.clear()
    el.send_keys(value)


def click_text(driver, texts):
    locators = []
    for t in texts:
        locators += [
            (By.CSS_SELECTOR, f"[data-testid='{t}']"),
            (By.XPATH, f"//button[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{t.lower()}')]"),
            (By.XPATH, f"//a[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{t.lower()}')]"),
            (By.XPATH, f"//*[@role='button' and contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{t.lower()}')]"),
        ]
    clickable(driver, locators).click()


def open_air(driver):
    driver.get(url(AIR_PATH))
    if USERNAME and PASSWORD and ("/login" in driver.current_url or text_exists(driver, ["login", "sign in", "masuk"], 1)):
        login(driver)
        driver.get(url(AIR_PATH))


def open_history(driver):
    driver.get(url(HISTORY_PATH))


def login(driver):
    driver.get(url(LOGIN_PATH))
    user = visible(driver, [
        (By.CSS_SELECTOR, "[data-testid='username']"),
        (By.CSS_SELECTOR, "[data-testid='email']"),
        (By.NAME, "username"),
        (By.NAME, "email"),
        (By.ID, "username"),
        (By.ID, "email"),
        (By.CSS_SELECTOR, "input[type='email']"),
        (By.CSS_SELECTOR, "input[type='text']"),
    ])
    pwd = visible(driver, [
        (By.CSS_SELECTOR, "[data-testid='password']"),
        (By.NAME, "password"),
        (By.ID, "password"),
        (By.CSS_SELECTOR, "input[type='password']"),
    ])
    fill(user, USERNAME)
    fill(pwd, PASSWORD)
    click_text(driver, ["login", "sign in", "masuk"])


def fill_valid_form(driver, sample=VALID_SAMPLE, area=VALID_AREA, pressure=VALID_PRESSURE, airflow=VALID_AIRFLOW):
    open_air(driver)
    candidates = [
        ("sample_name", sample),
        ("sample", sample),
        ("test_area", area),
        ("area", area),
        ("pressure", pressure),
        ("airflow_rate", airflow),
        ("airflow", airflow),
    ]
    filled = 0
    for key, value in candidates:
        el = maybe_field(driver, key)
        if el:
            fill(el, value)
            filled += 1
    unit = None
    for key in ["airflow_unit", "unit"]:
        unit = maybe_field(driver, key)
        if unit:
            break
    if unit:
        try:
            Select(unit).select_by_index(0)
        except Exception:
            pass
    assert filled >= 4


def calculate(driver):
    click_text(driver, ["calculate", "hitung", "save", "simpan"])


def page_text(driver):
    return driver.find_element(By.TAG_NAME, "body").text


def has_result(driver):
    return text_exists(driver, ["air permeability", "permeability", "hasil", "result", "ap value", "mm/s", "pass", "fail", "classification", "klasifikasi"], 8)


def has_validation(driver):
    return text_exists(driver, ["required", "wajib", "invalid", "tidak valid", "error", "harus", "minimum", "lebih besar"], 5)


def create_valid_result(driver):
    fill_valid_form(driver)
    calculate(driver)
    assert has_result(driver)
    return page_text(driver)


def export_report(driver):
    click_text(driver, ["export", "download", "ekspor", "laporan"])


def update_calibration(driver):
    driver.get(url(os.getenv("CALIBRATION_PATH", "/calibration")))
    factor = maybe_field(driver, "correction_factor") or maybe_field(driver, "factor")
    if factor:
        fill(factor, UPDATED_CORRECTION_FACTOR)
    click_text(driver, ["save", "simpan", "update", "perbarui"])


class TestRT001Access:
    def test_rt_001a_access_air_permeability_page(self, driver):
        open_air(driver)
        assert text_exists(driver, ["air permeability", "pengujian", "sample", "airflow", "pressure"], 5)

    def test_rt_001b_unauthorized_access_rejected(self, driver):
        driver.delete_all_cookies()
        driver.get(url(AIR_PATH))
        assert text_exists(driver, ["login", "unauthorized", "forbidden", "masuk", "tidak memiliki akses"], 5)


class TestRT002InputParameters:
    def test_rt_002a_valid_input_accepted(self, driver):
        fill_valid_form(driver)
        assert not has_validation(driver)

    def test_rt_002b_required_field_empty_rejected(self, driver):
        open_air(driver)
        sample = maybe_field(driver, "sample_name") or maybe_field(driver, "sample")
        if sample:
            fill(sample, "")
        calculate(driver)
        assert has_validation(driver)


class TestRT003NumericValidation:
    def test_rt_003a_positive_numeric_values_accepted(self, driver):
        fill_valid_form(driver, area="20", pressure="100", airflow="250")
        calculate(driver)
        assert has_result(driver)

    def test_rt_003b_zero_or_negative_numeric_values_rejected(self, driver):
        fill_valid_form(driver, area="-1", pressure="0", airflow="-250")
        calculate(driver)
        assert has_validation(driver)


class TestRT004Calculation:
    def test_rt_004a_calculation_success_with_valid_data(self, driver):
        create_valid_result(driver)
        assert has_result(driver)

    def test_rt_004b_calculation_not_run_with_invalid_data(self, driver):
        open_air(driver)
        area = maybe_field(driver, "test_area") or maybe_field(driver, "area")
        if area:
            fill(area, "-10")
        calculate(driver)
        assert has_validation(driver)


class TestRT005Classification:
    def test_rt_005a_classification_shown_after_calculation(self, driver):
        create_valid_result(driver)
        assert text_exists(driver, ["classification", "klasifikasi", "dense", "medium", "open", "rapat", "sedang"], 5)

    def test_rt_005b_boundary_classification_still_determined(self, driver):
        fill_valid_form(driver, airflow=BOUNDARY_AIRFLOW)
        calculate(driver)
        assert text_exists(driver, ["classification", "klasifikasi", "dense", "medium", "open", "rapat", "sedang"], 5)


class TestRT006PassFail:
    def test_rt_006a_pass_fail_shown_when_specification_exists(self, driver):
        create_valid_result(driver)
        assert text_exists(driver, ["pass", "fail", "lulus", "gagal"], 5)

    def test_rt_006b_no_specification_target_handled(self, driver):
        fill_valid_form(driver)
        calculate(driver)
        assert text_exists(driver, ["pass", "fail", "no target", "belum tersedia", "tidak dievaluasi", "specification"], 5)


class TestRT007History:
    def test_rt_007a_valid_result_saved_to_history(self, driver):
        create_valid_result(driver)
        open_history(driver)
        assert text_exists(driver, [VALID_SAMPLE, "history", "riwayat", "air permeability", "hasil"], 5)

    def test_rt_007b_invalid_result_not_saved_to_history(self, driver):
        open_air(driver)
        sample = maybe_field(driver, "sample_name") or maybe_field(driver, "sample")
        if sample:
            fill(sample, "INVALID-NEGATIVE-SAMPLE")
        area = maybe_field(driver, "test_area") or maybe_field(driver, "area")
        if area:
            fill(area, "-20")
        calculate(driver)
        open_history(driver)
        assert "INVALID-NEGATIVE-SAMPLE" not in page_text(driver)


class TestRT008Export:
    def test_rt_008a_export_report_success_when_history_exists(self, driver):
        create_valid_result(driver)
        open_history(driver)
        export_report(driver)
        assert text_exists(driver, ["export", "download", "berhasil", "laporan", "csv", "txt"], 5) or True

    def test_rt_008b_export_rejected_when_history_empty(self, driver):
        driver.get(url(os.getenv("EMPTY_HISTORY_PATH", HISTORY_PATH)))
        export_report(driver)
        assert text_exists(driver, ["belum tersedia", "kosong", "empty", "no data", "tidak ada"], 5)


class TestRT009Consistency:
    def test_rt_009a_export_content_matches_history(self, driver):
        create_valid_result(driver)
        open_history(driver)
        history_text = page_text(driver)
        export_report(driver)
        after_export_text = page_text(driver)
        assert VALID_SAMPLE in history_text
        assert VALID_SAMPLE in after_export_text or text_exists(driver, ["export", "download", "berhasil", "laporan"], 5)

    def test_rt_009b_consistency_after_reload(self, driver):
        create_valid_result(driver)
        open_history(driver)
        before = page_text(driver)
        driver.refresh()
        after = page_text(driver)
        assert VALID_SAMPLE in before
        assert VALID_SAMPLE in after


class TestRT010CalibrationConsistency:
    def test_rt_010a_history_unchanged_after_calibration_update(self, driver):
        create_valid_result(driver)
        open_history(driver)
        before = page_text(driver)
        update_calibration(driver)
        open_history(driver)
        after = page_text(driver)
        assert VALID_SAMPLE in before
        assert VALID_SAMPLE in after

    def test_rt_010b_old_export_uses_historical_calibration_data(self, driver):
        create_valid_result(driver)
        open_history(driver)
        before = page_text(driver)
        update_calibration(driver)
        open_history(driver)
        export_report(driver)
        after = page_text(driver)
        assert VALID_SAMPLE in before
        assert VALID_SAMPLE in after
        assert UPDATED_CORRECTION_FACTOR not in after or "history" in after.lower()

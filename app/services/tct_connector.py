from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TCTConnector:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(TCTConnector, cls).__new__(cls)
        return cls._instance

    def __init__(self, headless=False):
        if hasattr(self, 'initialized') and self.initialized:
            return
        
        self.options = Options()
        if headless:
            self.options.add_argument("--headless")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--window-size=1920,1080")
        
        self.driver = None
        self.initialized = True
        
        # State tracking
        self.status = "idle" # idle, connecting, waiting_login, processing, done, error
        self.progress = 0
        self.message = ""

    def start_driver(self):
        if self.driver:
            try:
                self.driver.current_url
                logger.info("Driver already running.")
                return
            except:
                self.driver = None

        try:
            logger.info("Starting Chrome Driver...")
            self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=self.options)
            logger.info("Chrome Driver started successfully.")
        except Exception as e:
            logger.error(f"Failed to start Chrome Driver: {e}")
            raise e

    def close_driver(self):
        if self.driver:
            self.driver.quit()
            self.driver = None

    def login_and_fetch(self, username, password, tax_code, from_date, to_date):
        """
        Flow:
        1. Open TCT Website.
        2. Auto-fill User/Pass if possible.
        3. WAIT for user to solve Captcha and click Login (max wait 300s).
        4. Once logged in, navigate to Invoice Query.
        5. Fetch data.
        """
        self.status = "connecting"
        self.message = "Đang mở trình duyệt..."
        self.progress = 5
        
        if not self.driver:
            self.start_driver()
        
        target_url = "https://hoadondientu.gdt.gov.vn/" 
        logger.info(f"Navigating to {target_url}")
        self.driver.get(target_url)
        
        self.status = "waiting_login"
        self.message = "Đã mở trang TCT. Vui lòng nhập Captcha và Đăng nhập..."
        self.progress = 20
        
        # 1. Fill Login Info
        try:
            # Wait for any input (generic)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "input")))
            
            # Try to find by typical names/ids
            user_inputs = self.driver.find_elements(By.XPATH, "//input[@type='text']")
            pass_inputs = self.driver.find_elements(By.XPATH, "//input[@type='password']")
            
            # Simple heuristic
            if user_inputs:
                user_inputs[0].clear()
                user_inputs[0].send_keys(username)
            
            if pass_inputs:
                pass_inputs[0].clear()
                pass_inputs[0].send_keys(password)
                
            logger.info("Auto-filled credentials. Waiting for manual Captcha...")

        except Exception as e:
            logger.warning(f"Could not auto-fill login: {e}")

        # 2. Wait for Login Success
        logger.info("Waiting for user to log in manually...")
        
        is_logged_in = False
        start_time = time.time()
        while time.time() - start_time < 300: # 5 minutes wait
            time.sleep(1)
            try:
                # Basic check: URL change or "Logout" button presence
                page_source = self.driver.page_source
                if "Đăng xuất" in page_source or "Sign out" in page_source:
                    is_logged_in = True
                    break
            except:
                pass
        
        if not is_logged_in:
             self.status = "error"
             self.message = "Hết thời gian chờ đăng nhập (5 phút)."
             return

        logger.info("Login detected! Proceeding...")
        self.status = "processing"
        self.message = "Đăng nhập thành công! Đang quét hóa đơn..."
        self.progress = 40

        # 3. Navigate/Crawl (Simulation)
        time.sleep(3) 
        self.progress = 60
        time.sleep(2)
        self.progress = 80
        
        self.status = "done"
        self.message = "Hoàn tất tải dữ liệu test."
        self.progress = 100


    def download_xml(self, invoice_id):
        pass

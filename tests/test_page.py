import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import expect, sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
        cls.addClassCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.url = f'http://127.0.0.1:{server.server_port}/'
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(4000)
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.page.on('response', lambda r: self.errors.append(r.url) if r.status >= 400 else None)
        self.assertEqual(self.page.goto(self.url).status, 200)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def test_document(self):
        self.assertTrue(self.page.title().strip())
        expect(self.page.locator('html')).to_have_attribute('lang', 'ru')
        expect(self.page.locator('h1')).to_be_visible()
        expect(self.page.get_by_role('main')).to_be_visible()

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

    def test_responsive_layout(self):
        for width in (375, 600, 767, 768, 1023, 1024, 1440):
            with self.subTest(width=width):
                self.page.set_viewport_size({'width': width, 'height': 850})
                self.page.evaluate('document.fonts.ready')
                self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
                box = self.page.locator('main').bounding_box()
                self.assertGreater(box['width'], 0)
                self.assertGreaterEqual(box['x'], -1)
                self.assertLessEqual(box['x'] + box['width'], width + 1)

    def test_images(self):
        images = self.page.locator('main img')
        expect(images).to_have_count(8)
        for image in images.all():
            image.scroll_into_view_if_needed()
            self.assertTrue((image.get_attribute('alt') or '').strip())
            image.evaluate('img => img.decode()')
            self.assertGreater(image.evaluate('img => img.naturalWidth'), 0)

    def test_fonts(self):
        faces = self.page.evaluate("""async () => {
            await document.fonts.ready;
            return Array.from(document.fonts, f => [f.family, f.status]);
        }""")
        self.assertTrue(any(status == 'loaded' for _, status in faces), faces)
        self.assertFalse([family for family, status in faces if status == 'error'])

    def test_likes_are_independent(self):
        icons = self.page.locator('.card__icon-button')
        button = self.page.locator('.card__like-button').first
        icons.first.click()
        expect(button).to_have_text('Unlike')
        expect(icons.first).to_have_attribute('aria-pressed', 'true')
        expect(icons.nth(1)).to_have_attribute('aria-pressed', 'false')
        button.click()
        expect(button).to_have_text('Like')
        expect(icons.first).to_have_attribute('aria-pressed', 'false')

    def test_dialog_keyboard(self):
        trigger = self.page.locator('.save-button')
        dialog = self.page.locator('dialog')
        for key in ('Escape', 'Enter'):
            trigger.press('Enter')
            expect(dialog).to_be_visible()
            self.page.keyboard.press(key)
            expect(dialog).not_to_be_visible()
            expect(trigger).to_be_focused()

    def test_skip_to_content(self):
        self.page.keyboard.press('Tab')
        link = self.page.locator('a[href="#main-content"]')
        self.assertEqual(link.count(), 1)
        expect(link).to_be_focused()
        expect(link).to_be_in_viewport()
        self.page.keyboard.press('Enter')
        expect(self.page.locator('main')).to_be_focused()

    def test_readable_without_scripts(self):
        page = self.browser.new_page(java_script_enabled=False)
        self.addCleanup(page.close)
        page.goto(self.url)
        expect(page.locator('main h2').first).to_be_visible()
        self.assertGreater(len(page.locator('main').inner_text()), 300)

import unittest
from apache_access_log_summary import summarize

LINE1 = '192.0.2.1 - - [10/Oct/2000:13:55:36 -0700] "GET /index.html HTTP/1.1" 200 2326 "-" "Agent/1"'
LINE2 = '192.0.2.1 - - [10/Oct/2000:13:55:37 -0700] "GET /index.html HTTP/1.1" 404 - "-" "Agent/1"'
class LogTests(unittest.TestCase):
    def test_status_paths_and_bytes(self):
        result = summarize(LINE1 + "\n" + LINE2)
        self.assertEqual(result["statusCounts"], {"200": 1, "404": 1})
        self.assertEqual(result["topPaths"][0], {"path": "/index.html", "count": 2})
        self.assertEqual(result["numericResponseBytes"], 2326)
    def test_malformed_line_with_number(self):
        result = summarize(LINE1 + "\nnot a log")
        self.assertEqual(result["errors"][0]["line"], 2)
    def test_empty_log(self):
        self.assertEqual(summarize("")["recordCount"], 0)
    def test_request_with_query(self):
        result = summarize(LINE1.replace("/index.html", "/x?q=1"))
        self.assertEqual(result["topPaths"][0]["path"], "/x?q=1")
    def test_escaped_quote_in_request_target(self):
        line = LINE1.replace("/index.html", r'/say/\"hi')
        result = summarize(line)
        self.assertEqual(result["recordCount"], 1)
        self.assertEqual(result["malformedCount"], 0)
    def test_escaped_quote_in_user_agent(self):
        line = LINE1.replace('"Agent/1"', r'"Agent/\"1"')
        result = summarize(line)
        self.assertEqual(result["recordCount"], 1)
        self.assertEqual(result["malformedCount"], 0)
    def test_client_counts(self):
        result = summarize(LINE1 + "\n" + LINE1.replace("192.0.2.1", "198.51.100.2"))
        self.assertEqual(len(result["topClients"]), 2)

if __name__ == "__main__": unittest.main()
